from collections.abc import Mapping
from typing import Any, Generic, Self, TypeVar

from sqlalchemy import inspect
from sqlalchemy.ext.hybrid import hybrid_property

TDict = TypeVar("TDict", bound=Mapping[str, Any])


class DictMixin(Generic[TDict]):
    def asdict(self: Self, omit: set[str] | None = None) -> TDict:
        """
        Return the object as dictionary.
        Note that attributes starting with `_` are always omited.
        Omit keys present in *omit*.

        Args:
            omit: Set of keys to be omitted in the dictionary.
                If none, all attributes are returned.
        """
        if omit is None:
            omit = set()

        unloaded = inspect(self).unloaded  # ty: ignore[missing-union-attribute]
        d: dict[str, Any] = {}
        for key in self.__mapper__.c.keys():  # ty: ignore[missing-attribute]
            if key in omit:
                continue
            if not key.startswith("_") and key not in unloaded:
                d[key] = getattr(self, key)

        for key, prop in inspect(self.__class__).all_orm_descriptors.items():  # ty: ignore[missing-union-attribute]
            if key in omit:
                continue
            if isinstance(prop, hybrid_property):
                d[key] = getattr(self, key)
        return d  # ty: ignore[invalid-explicit-return]


class UpdateMixin:
    def patch(self: Self, **kwargs) -> None:
        """
        Update model fields with provided keyword arguments.
        Do not alter attributes not in kwargs

        Args:
            **kwargs: Key-value pairs to update the model fields.
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)

    def put(self: Self, **kwargs) -> None:
        """
        Update all model fields with provided keyword arguments or set them to none.

        Args:
            **kwargs: Key-value pairs to update the model fields.
        """
        for key in self.__mapper__.c.keys():  # ty: ignore[missing-attribute]
            if key.startswith("_"):
                continue
            if key in kwargs:
                setattr(self, key, kwargs[key])
            else:
                setattr(self, key, None)

        for key, prop in inspect(self.__class__).all_orm_descriptors.items():  # ty: ignore[missing-union-attribute]
            if not isinstance(prop, hybrid_property):
                continue
            if key in kwargs:
                setattr(self, key, kwargs[key])
            else:
                setattr(self, key, None)
