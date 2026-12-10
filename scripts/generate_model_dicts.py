"""Generate ``src/mmisp/db/model_dicts.pyi``.

The stub contains one ``TypedDict`` per ORM model that uses ``DictMixin["<Model>Dict"]``.
It mirrors what ``DictMixin.asdict`` returns at runtime: all mapped columns
(except ``_``-prefixed ones) plus all hybrid properties.

The file is a stub only (no ``model_dicts.py`` exists); models import from it
inside ``if TYPE_CHECKING:`` blocks, so it is used by type checkers only.

Usage:
    CONNECTION_INIT=False uv run python scripts/generate_model_dicts.py          # write
    CONNECTION_INIT=False uv run python scripts/generate_model_dicts.py --check  # CI: fail if outdated
"""

import argparse
import datetime
import os
import re
import sys
import types
import typing
from pathlib import Path

os.environ.setdefault("CONNECTION_INIT", "False")

from sqlalchemy import inspect  # noqa: E402
from sqlalchemy.ext.hybrid import hybrid_property  # noqa: E402
from sqlalchemy.orm import Mapped  # noqa: E402

import mmisp.db.all_models  # noqa: E402, F401
from mmisp.db.database import Base  # noqa: E402
from mmisp.db.mixins import DictMixin  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT / "src" / "mmisp" / "db" / "models"
OUTPUT = ROOT / "src" / "mmisp" / "db" / "model_dicts.pyi"

DICT_REF = re.compile(r"DictMixin\[\"(\w+)Dict\"\]")

HEADER = '''"""TypedDicts describing ``DictMixin.asdict()`` results.

GENERATED FILE - DO NOT EDIT.
Regenerate with: ``uv run python scripts/generate_model_dicts.py``
"""
'''


class Unrenderable(Exception):
    pass


def referenced_models() -> set[str]:
    """Model names referenced as ``DictMixin["<Name>Dict"]`` in the model sources."""
    names: set[str] = set()
    for path in MODELS_DIR.glob("*.py"):
        names.update(DICT_REF.findall(path.read_text()))
    return names


def render(tp: typing.Any, imports: set[str]) -> str:
    """Render a runtime type object as source code. Raises Unrenderable for unknown types."""
    if tp is None or tp is type(None):
        return "None"
    if tp is typing.Any:
        imports.add("Any")
        return "Any"
    if tp in (int, str, bool, float, bytes):
        return tp.__name__
    if tp in (dict, list):
        return tp.__name__
    if tp in (datetime.datetime, datetime.date, datetime.time, datetime.timedelta):
        imports.add(tp.__name__)
        return tp.__name__

    origin = typing.get_origin(tp)
    args = typing.get_args(tp)
    if origin in (typing.Union, types.UnionType):
        parts = [render(a, imports) for a in args]
        # keep None last for readability
        parts.sort(key=lambda p: p == "None")
        return " | ".join(dict.fromkeys(parts))
    if origin in (list, dict, set, tuple) and args:
        return f"{origin.__name__}[{', '.join(render(a, imports) for a in args)}]"

    raise Unrenderable(repr(tp))


def column_annotation(cls: type, key: str) -> typing.Any | None:
    """Return the inner type of ``Mapped[...]`` for *key*, searching the MRO."""
    for klass in cls.__mro__:
        ann = klass.__dict__.get("__annotations__", {}).get(key)
        if ann is not None and typing.get_origin(ann) is Mapped:
            return typing.get_args(ann)[0]
    return None


def column_fallback(column: typing.Any) -> typing.Any:
    """Derive a python type from the SQL column type."""
    try:
        tp = column.type.python_type
    except NotImplementedError:
        return typing.Any
    return tp | None if getattr(column, "nullable", True) else tp


def field_type(cls: type, key: str, column: typing.Any, imports: set[str]) -> str:
    for candidate in (column_annotation(cls, key), column_fallback(column)):
        if candidate is None:
            continue
        local: set[str] = set()
        try:
            rendered = render(candidate, local)
        except Unrenderable:
            continue
        imports |= local
        return rendered
    imports.add("Any")
    return "Any"


def hybrid_type(prop: hybrid_property, imports: set[str]) -> str:
    ret = typing.get_type_hints(prop.fget).get("return", typing.Any)
    local: set[str] = set()
    try:
        rendered = render(ret, local)
    except Unrenderable:
        imports.add("Any")
        return "Any"
    imports |= local
    return rendered


def build_typeddict(cls: type, imports: set[str]) -> str:
    mapper = inspect(cls)
    lines = [f"class {cls.__name__}Dict(TypedDict, total=False):"]
    fields: dict[str, str] = {}

    for key, column in mapper.columns.items():
        if key.startswith("_"):
            continue
        fields[key] = field_type(cls, key, column, imports)

    for key, prop in mapper.all_orm_descriptors.items():
        if isinstance(prop, hybrid_property):
            fields[key] = hybrid_type(prop, imports)

    lines.extend(f"    {key}: {tp}" for key, tp in fields.items())
    if not fields:
        lines.append("    pass")
    return "\n".join(lines)


def generate() -> str:
    wanted = referenced_models()
    models = {
        m.class_.__name__: m.class_
        for m in Base.registry.mappers
        if issubclass(m.class_, DictMixin)
        and m.class_.__module__.startswith("mmisp.db.models.")
        and m.class_.__name__ in wanted
    }
    missing = wanted - models.keys()
    if missing:
        raise SystemExit(f"Referenced but not found as mapped models: {sorted(missing)}")

    imports: set[str] = set()
    bodies = [build_typeddict(models[name], imports) for name in sorted(models)]

    dt_imports = sorted(i for i in imports if i in {"datetime", "date", "time", "timedelta"})
    typing_imports = sorted({"TypedDict"} | (imports & {"Any"}))

    out = [HEADER]
    if dt_imports:
        out.append(f"from datetime import {', '.join(dt_imports)}")
    out.append(f"from typing import {', '.join(typing_imports)}")
    out.append("")
    return "\n".join(out) + "\n" + "\n\n".join(bodies) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="exit 1 if the stub file is outdated")
    args = parser.parse_args()

    content = generate()
    if args.check:
        current = OUTPUT.read_text() if OUTPUT.exists() else ""
        if current != content:
            print(f"{OUTPUT.relative_to(ROOT)} is outdated, run scripts/generate_model_dicts.py", file=sys.stderr)
            return 1
        return 0

    OUTPUT.write_text(content)
    print(f"wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
