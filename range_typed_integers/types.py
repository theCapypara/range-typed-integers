from dataclasses import dataclass
from typing import NewType, Protocol, TypeVar, Generic, Any, Callable

try:
    from typing import Annotated  # type: ignore
except ImportError:
    from typing_extensions import Annotated  # type: ignore

C = TypeVar('C')
class Comparable(Protocol, Generic[C]):
    def __eq__(self, value: C, /) -> bool: ...
    def __lt__(self, value: C, /) -> bool: ...
    def __le__(self, value: C, /) -> bool: ...
    def __gt__(self, value: C, /) -> bool: ...
    def __ge__(self, value: C, /) -> bool: ...


T = TypeVar('T', bound=Comparable[Any])

@dataclass
class ValueRange(Generic[T]):
    """Type annotation. The type is only valid for values between self.min and self.max (inclusive)."""
    min: T
    max: T





GLOBAL_INTEGER_TYPES_AND_RANGES: dict[Callable[[], int], ValueRange[int]] = {}
'''
    Static dictionary of all defined integer types and their respective ranges.

    Values are the callable object that a NewType resolves to at runtime, keys are the respective ranges of those integer types.
'''



def register_ranged_int(newtype, range: ValueRange[int]):
    '''
    Registers the given newtype as a ranged-integer, with the given range as its value range.
    '''
    
    if not newtype.__supertype__ == int: # type: ignore
        raise TypeError("Cannot make a ranged integer out of a non-integer type!")
    
    GLOBAL_INTEGER_TYPES_AND_RANGES[newtype] = range
    return newtype



u8 = register_ranged_int(NewType('u8', int), ValueRange(0, 255))
i8 = register_ranged_int(NewType('i8', int), ValueRange(-128, 127))
u16 = register_ranged_int(NewType('u16', int), ValueRange(0, 65_535))
i16 = register_ranged_int(NewType('i16', int), ValueRange(-32_768, 32_767))
u32 = register_ranged_int(NewType('u32', int), ValueRange(0, 4_294_967_295))
i32 = register_ranged_int(NewType('i32', int), ValueRange(-2_147_483_648, 2_147_483_647))
u64 = register_ranged_int(NewType('u64', int), ValueRange(0, 18_446_744_073_709_551_615))
i64 = register_ranged_int(NewType('i64', int), ValueRange(-9_223_372_036_854_775_808, 9_223_372_036_854_775_807))
