from datetime import datetime, timezone

from sqlalchemy import DateTime, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from mmisp.db.types import DBUUID

from ..database import Base


class GalaxyClusterBlocklist(Base):
    __tablename__ = "galaxy_cluster_blocklists"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cluster_uuid: Mapped[str] = mapped_column(String(40), unique=True)
    created: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    cluster_info: Mapped[str] = mapped_column(Text)
    comment: Mapped[str | None] = mapped_column(Text)
    cluster_orgc: Mapped[str] = mapped_column(String(255))
    __table_args__ = ({"extend_existing": True},)


class EventBlocklist(Base):
    __tablename__ = "event_blocklists"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    event_uuid: Mapped[str] = mapped_column(DBUUID)
    created: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    event_info: Mapped[str] = mapped_column(Text)
    comment: Mapped[str | None] = mapped_column(Text)
    event_orgc: Mapped[str] = mapped_column(String(255))
    __table_args__ = (
        Index("ix_event_blocklists_event_uuid", "event_uuid", unique=False),
        {"extend_existing": True},
    )


class OrgBlocklist(Base):
    __tablename__ = "org_blocklists"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    org_uuid: Mapped[str] = mapped_column(DBUUID)
    created: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    org_name: Mapped[str] = mapped_column(String(255))
    comment: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (
        Index("ix_org_blocklists_org_uuid", "org_uuid", unique=False),
        {"extend_existing": True},
    )
