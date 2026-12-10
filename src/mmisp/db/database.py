import asyncio
import contextlib
import logging
import os
import time
from collections.abc import AsyncGenerator, AsyncIterator
from contextvars import ContextVar
from typing import ClassVar, Self, TypeAlias, TypedDict

from alembic.config import Config as AlembicConfig
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import MetaData
from sqlalchemy.engine.url import URL, make_url
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeMeta, Mapped, declarative_base
from sqlalchemy.pool import NullPool

from mmisp.db.config import config

logger = logging.getLogger(__name__)


def _build_alembic_config() -> AlembicConfig:
    """Build an Alembic Config pointing to the bundled migrations directory.

    All configuration is set programmatically — no alembic.ini file required.
    """
    migrations_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "migrations"))

    cfg = AlembicConfig()
    cfg.set_main_option("script_location", migrations_dir)
    cfg.set_main_option("sqlalchemy.url", "")
    return cfg


async def _check_migration_status(engine: AsyncEngine) -> None:
    """Check if the database is on the latest Alembic revision.

    Logs a warning if pending migrations exist. Never raises.
    """
    try:
        cfg = _build_alembic_config()
        script = ScriptDirectory.from_config(cfg)
        expected_heads = set(script.get_heads())

        def _get_current_heads(connection: object) -> set[str]:
            ctx = MigrationContext.configure(connection)  # ty: ignore[invalid-argument-type]
            return set(ctx.get_current_heads())

        async with engine.connect() as conn:
            current_heads = await conn.run_sync(_get_current_heads)

        if current_heads != expected_heads:
            logger.warning(
                "Database is not up to date. "
                "Current heads: %s, expected: %s. "
                "Run 'mmisp-db db-upgrade' to apply pending migrations.",
                current_heads,
                expected_heads,
            )
    except Exception as exc:
        logger.warning("Could not check migration status: %s", exc)


async def _check_migration_status_isolated(db_url: URL, *, hide_parameters: bool) -> None:
    """Run the migration check on a throwaway ``NullPool`` engine.

    ``init()`` may have to run this through ``asyncio.run()`` because no event
    loop exists yet (module import, CLI start-up). ``asyncio.run()`` closes its
    temporary loop afterwards, so any connection created there must not be
    handed back out later: a pooled connection bound to that dead loop would be
    checked out from the *real* loop and raise ``RuntimeError: ... got Future
    ... attached to a different loop``.

    ``aiosqlite`` happens to survive that because it creates its futures on the
    running loop at call time, but ``aiomysql`` binds a stream reader to the
    loop the connection was created on, so MySQL-backed runs fail on the first
    query. ``NullPool`` closes the connection instead of pooling it, and the
    engine is disposed before the loop goes away, so nothing can leak.
    """
    engine = create_async_engine(db_url, echo=False, hide_parameters=hide_parameters, poolclass=NullPool)
    try:
        await _check_migration_status(engine)
    finally:
        await engine.dispose()


Session: TypeAlias = AsyncSession

# , poolclass=NullPool)
# async_session = sessionmaker(autoflush=False, expire_on_commit=False, class_=AsyncSession, bind=engine)

# Base = declarative_base()


def generate_typeddict_for_model(model_cls: type) -> type:
    hints = model_cls.__annotations__
    #    get_type_hints(model_cls, include_extras=True)
    fields = {}
    for attr, typ in hints.items():
        if getattr(typ, "__origin__", None) is Mapped:
            inner_type = typ.__args__[0]
            fields[attr] = inner_type
    name = f"{model_cls.__name__}Dict"
    # dynamic TypedDict, cannot be checked statically
    td = TypedDict(name, fields)  # ty: ignore[mismatched-typeddict-name, invalid-argument-type]
    return td


class AutoDictMeta(DeclarativeMeta):
    def __new__(mcs, name, bases, namespace):  # noqa
        cls = super().__new__(mcs, name, bases, namespace)
        if "__tablename__" in namespace:  # Only real tables
            td = generate_typeddict_for_model(cls)
            cls.__annotations__["DictType"] = ClassVar[td]  # Store for typing
        return cls


_naming_convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

Base = declarative_base(metaclass=AutoDictMeta, metadata=MetaData(naming_convention=_naming_convention))

_no_database: str = "DatabaseSessionManager is not initialized"

dry_run: ContextVar[bool] = ContextVar("dry_run", default=False)


class DatabaseSessionManager:
    def __init__(self: Self, db_url: str | None = config.DATABASE_URL) -> None:
        self._engine: AsyncEngine | None = None
        self._sessionmaker: async_sessionmaker[AsyncSession] | None = None

        assert db_url is not None
        self._url = make_url(db_url)

    def init(self: Self, nullpool: bool = False, check_migration: bool = True) -> None:
        retries = 0
        while retries < config.MAX_RETRIES:
            try:
                if nullpool:
                    self._engine = create_async_engine(
                        self._url, echo=False, hide_parameters=not (config.DEBUG), poolclass=NullPool
                    )
                else:
                    self._engine = create_async_engine(
                        self._url, echo=False, hide_parameters=not (config.DEBUG), pool_recycle=3600
                    )
                break
            except OperationalError as e:
                retries += 1
                print(f"Attempt {retries} failed: {e}")
                time.sleep(config.RETRY_SLEEP)
        self._sessionmaker = async_sessionmaker(autoflush=False, expire_on_commit=False, bind=self._engine)
        if not check_migration:
            return

        # Check migration status (non-blocking warning only).
        # Deliberately kept off the main engine's pool — see
        # _check_migration_status_isolated().
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            # No running event loop — create one
            asyncio.run(_check_migration_status_isolated(self._url, hide_parameters=not config.DEBUG))
        else:
            loop.create_task(_check_migration_status_isolated(self._url, hide_parameters=not config.DEBUG))

    async def close(self: Self) -> None:
        if self._engine is None:
            raise Exception(_no_database)
        await self._engine.dispose()
        self._engine = None
        self._sessionmaker = None

    @contextlib.asynccontextmanager
    async def connect(self: Self) -> AsyncGenerator[AsyncConnection]:
        if self._engine is None:
            raise Exception(_no_database)

        async with self._engine.begin() as connection:
            try:
                yield connection
            except Exception:
                await connection.rollback()
                raise

    @contextlib.asynccontextmanager
    async def session(self: Self) -> AsyncGenerator[AsyncSession]:
        if self._sessionmaker is None:
            raise Exception(_no_database)

        session = self._sessionmaker()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    # Used for testing
    async def create_all(self: Self, engine: AsyncEngine | None = None) -> None:
        if engine is None:
            engine = self._engine
        assert engine is not None

        retries = 0
        while retries < config.MAX_RETRIES:
            try:
                async with engine.begin() as conn:
                    await conn.run_sync(Base.metadata.create_all)
                break
            except OperationalError as e:
                retries += 1
                print(f"Attempt {retries} failed: {e}")
                time.sleep(config.RETRY_SLEEP)

    async def drop_all(self: Self, engine: AsyncEngine | None = None) -> None:
        if engine is None:
            engine = self._engine
        assert engine is not None
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)  # type:ignore[attr-defined]


async def get_db() -> AsyncIterator[Session]:
    assert sessionmanager is not None
    async with sessionmanager.session() as session:
        yield session
        if dry_run.get():
            await session.rollback()


async def create_all_models() -> None:
    assert sessionmanager is not None
    await sessionmanager.create_all()


sessionmanager = None
if config.CONNECTION_INIT:
    sessionmanager = DatabaseSessionManager()
    sessionmanager.init(check_migration=config.CHECK_MIGRATION)
