from __future__ import annotations

import warnings
from collections.abc import Callable
from typing import (
    Annotated,
    Any,
    Protocol,
    TypeGuard,
    Union,  # pyright: ignore[reportDeprecated]
    get_args,
    get_origin,
    get_type_hints,
)

from range_typed_integers.types import (
    RANGES,
    ValueRange,
    i8,
    i16,
    i32,
    i64,
    u8,
    u16,
    u32,
    u64,
)


def u8_checked(value: int) -> u8:
    r = get_range(u8)
    assert r
    if r.min <= value <= r.max:
        return u8(value)
    raise IntegerBoundError(
        f"Value {value} is out of range for u8 (must be between {r.min} and {r.max})"
    )


def i8_checked(value: int) -> i8:
    r = get_range(i8)
    assert r
    if r.min <= value <= r.max:
        return i8(value)
    raise IntegerBoundError(
        f"Value {value} is out of range for i8 (must be between {r.min} and {r.max})"
    )


def u16_checked(value: int) -> u16:
    r = get_range(u16)
    assert r
    if r.min <= value <= r.max:
        return u16(value)
    raise IntegerBoundError(
        f"Value {value} is out of range for u16 (must be between {r.min} and {r.max})"
    )


def i16_checked(value: int) -> i16:
    r = get_range(i16)
    assert r
    if r.min <= value <= r.max:
        return i16(value)
    raise IntegerBoundError(
        f"Value {value} is out of range for i16 (must be between {r.min} and {r.max})"
    )


def u32_checked(value: int) -> u32:
    r = get_range(u32)
    assert r
    if r.min <= value <= r.max:
        return u32(value)
    raise IntegerBoundError(
        f"Value {value} is out of range for u32 (must be between {r.min} and {r.max})"
    )


def i32_checked(value: int) -> i32:
    r = get_range(i32)
    assert r
    if r.min <= value <= r.max:
        return i32(value)
    raise IntegerBoundError(
        f"Value {value} is out of range for i32 (must be between {r.min} and {r.max})"
    )


def u64_checked(value: int) -> u64:
    r = get_range(u64)
    assert r
    if r.min <= value <= r.max:
        return u64(value)
    raise IntegerBoundError(
        f"Value {value} is out of range for u64 (must be between {r.min} and {r.max})"
    )


def i64_checked(value: int) -> i64:
    r = get_range(i64)
    assert r
    if r.min <= value <= r.max:
        return i64(value)
    raise IntegerBoundError(
        f"Value {value} is out of range for i64 (must be between {r.min} and {r.max})"
    )


class CheckIntWarning(UserWarning):
    """This warning is emitted when check_int could not find a type annotation for the given type."""


class IntegerBoundError(OverflowError):
    """Raised when an integer did not fit into its declared type."""


def check_int(
    typ: object,
    value: Any,
    *,
    suppress_warning_for_unresolved_hints: bool = False,
) -> bool:
    """
    Checks if the specified integer fits into the type typ.

    typ can either be a type or an object and an attribute name as a tuple. In the second case,
    the type info is extracted from the object using typing.get_type_info and the type annotation for the
    given attribute by name is used.

    If the type is an integer type and the value is an integer, this checks the range of the integer and returns
    whether it fits. If the integer type is not annotated with a range, this returns True.

    This will raise a ValueError if the type passed in is a valid integer type, but the value is not an integer.

    If the type is not a subclass of int, this always returns True.
    """
    if isinstance(typ, tuple):
        try:
            typ = get_type_hints(typ[0], include_extras=True)[typ[1]]
        except (IndexError, KeyError):
            if not suppress_warning_for_unresolved_hints:
                warnings.warn(
                    f"The type {typ[0]} does not have a type hint for {typ[1]}. "
                    f"Make sure the hint is present on the class (!).",
                    CheckIntWarning,
                )

    if is_optional(typ) and value is None:
        return True

    r = get_range(typ, _warn_stack_level=3)

    if not isinstance(value, int):
        try:
            if r is not None or issubclass(typ, int):  # type: ignore
                raise ValueError(f"The value {value} must be an int.")
        except TypeError:
            # TypeError: issubclass() arg 1 must be a class
            # In that case the type doesn't seem to be an integer or any subclass, so we continue.
            pass

    if r is not None:
        return r.min <= value <= r.max
    return True


def get_range(typ: object, *, _warn_stack_level: int = 2) -> ValueRange[int] | None:
    """
    Returns the ValueRange object bound to ``typ``, if ``typ`` is a newtype of `int`
    registered with `register_ranged_int()`.

    If it's not registered with `register_ranged_int()`, None is returned.
    """
    if is_optional(typ):
        typ = next(arg for arg in typ.__args__ if arg is not type(None))

    if is_valid_newtype(typ):
        return RANGES.get(typ)
    else:
        # BELOW: Deprecated support for `NewType("I", Annotated[int, ValueRange(X, Y)])`

        annotated = getattr(typ, "__supertype__", typ)
        if get_origin(annotated) is not Annotated:
            return None

        base, *metadata = get_args(annotated)
        r = next((m for m in metadata if isinstance(m, ValueRange)), None)
        if r is None:
            return None
        if not (isinstance(base, type) and issubclass(base, int)):
            raise ValueError(f"The type {typ} must be a subclass of {int}.")  # noqa: TRY004

        warnings.warn(
            "Declaring ranged integers using Annotated[int, ValueRange(...)] is deprecated. "
            "Use a NewType of int and register it with register_ranged_int() instead.",
            DeprecationWarning,
            stacklevel=_warn_stack_level,
        )
        return r


class ObjectWithArgs(Protocol):
    __args__: tuple[type | None, ...]


def is_optional(typ: Any) -> TypeGuard[ObjectWithArgs]:
    return bool(
        hasattr(typ, "__origin__")
        and typ.__origin__ == Union  # pyright: ignore[reportDeprecated]
        and hasattr(typ, "__args__")
        and type(None) in typ.__args__
        and len(typ.__args__) == 2
    )


def is_valid_newtype(typ: Any) -> TypeGuard[Callable[[int], int]]:
    return getattr(typ, "__supertype__", None) == int
