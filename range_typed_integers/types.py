from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Generic, NewType, Protocol, TypeVar


class Comparable(Protocol):
    def __lt__(self, value: Any, /) -> bool: ...
    def __le__(self, value: Any, /) -> bool: ...
    def __gt__(self, value: Any, /) -> bool: ...
    def __ge__(self, value: Any, /) -> bool: ...


T = TypeVar("T", bound=Comparable)


@dataclass
class ValueRange(Generic[T]):
    """The type is only valid for values between self.min and self.max (inclusive)."""

    min: T
    max: T


RANGES: dict[Callable[[int], int], ValueRange[int]] = {}
"""
Static dictionary of all defined integer types and their respective ranges.

Values are the callable object that a NewType resolves to at runtime, keys are 
the respective ranges of those integer types.
"""


def register_ranged_int(newtype: Callable[[int], int], range: ValueRange[int]) -> None:
    """
    Registers the given newtype as a ranged-integer, with the given range as its value range.
    """

    if not isinstance(newtype, NewType) or not newtype.__supertype__ == int:
        raise TypeError("Cannot make a ranged integer out of a non-integer type!")

    RANGES[newtype] = range


u8 = NewType("u8", int)
register_ranged_int(u8, ValueRange(0, 255))

i8 = NewType("i8", int)
register_ranged_int(i8, ValueRange(-128, 127))

u16 = NewType("u16", int)
register_ranged_int(u16, ValueRange(0, 65_535))

i16 = NewType("i16", int)
register_ranged_int(i16, ValueRange(-32_768, 32_767))

u32 = NewType("u32", int)
register_ranged_int(u32, ValueRange(0, 4_294_967_295))

i32 = NewType("i32", int)
register_ranged_int(i32, ValueRange(-2_147_483_648, 2_147_483_647))

u64 = NewType("u64", int)
register_ranged_int(u64, ValueRange(0, 18_446_744_073_709_551_615))

i64 = NewType("i64", int)
register_ranged_int(
    i64,
    ValueRange(-9_223_372_036_854_775_808, 9_223_372_036_854_775_807),
)
