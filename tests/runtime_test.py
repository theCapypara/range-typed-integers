# ruff: noqa: UP045

from itertools import chain
from typing import Annotated, NewType, Optional

import pytest

from range_typed_integers import (
    IntegerBoundError,
    ValueRange,
    check_int,
    get_range,
    register_ranged_int,
    u8,
    u8_checked,
)


def test_get_range():
    assert get_range(int) is None
    assert get_range(None) is None
    assert get_range("abc") is None
    assert get_range(NewType("?", str)) is None
    assert ValueRange(min=0, max=255) == get_range(u8)
    assert ValueRange(min=0, max=255) == get_range(Optional[u8])
    custom_int = NewType("custom_int", int)
    register_ranged_int(custom_int, ValueRange(0, 456))
    assert ValueRange(min=0, max=456) == get_range(custom_int)
    assert ValueRange(min=0, max=456) == get_range(custom_int | None)


def test_deprecated_annotated():
    annotated = Annotated[int, ValueRange(0, 12)]
    newtype = NewType("newtype", annotated)  # pyright: ignore[reportGeneralTypeIssues]

    class AnnotatedClass:
        a: Annotated[int, ValueRange(0, 12)]
        b: newtype | None  # pyright: ignore[reportInvalidTypeForm]

    for typ in (annotated, newtype, Optional[annotated], None | newtype):
        with pytest.warns(DeprecationWarning):
            assert get_range(typ) == ValueRange(0, 12)

    for typ in (annotated, newtype, (AnnotatedClass, "a"), (AnnotatedClass, "b")):
        for value, expected in ((12, True), (13, False)):
            with pytest.warns(DeprecationWarning):
                assert check_int(typ, value) is expected

    with pytest.raises(ValueError):
        get_range(Annotated[str, ValueRange(0, 12)])


d_u8 = NewType("d_u8", int)
register_ranged_int(d_u8, ValueRange(0, 255))
f_u8 = NewType("f_u8", int)
register_ranged_int(f_u8, ValueRange(0, 255))


def test_check_int():
    class AnnotatedClass:
        a: int
        b: u8
        c: u8 | None
        d: d_u8
        f: f_u8 | None

    custom_u8 = NewType("custom_u8", int)
    register_ranged_int(custom_u8, ValueRange(0, 255))

    for i in range(256):
        assert check_int(int, i)
        assert check_int(u8, i)
        assert check_int(u8 | None, i)
        assert check_int(None | u8, i)
        assert check_int(custom_u8, i)
        assert check_int(custom_u8 | None, i)

        assert check_int((AnnotatedClass, "a"), i)
        assert check_int((AnnotatedClass, "b"), i)
        assert check_int((AnnotatedClass, "c"), i)
        assert check_int((AnnotatedClass, "d"), i)
        assert check_int((AnnotatedClass, "f"), i)

    for i in chain(range(-20, 0), range(256, 512)):
        assert check_int(int, i)
        assert not check_int(u8, i)
        assert not check_int(Optional[u8], i)
        assert not check_int(custom_u8, i)
        assert not check_int(custom_u8 | None, i)

        assert check_int((AnnotatedClass, "a"), i)
        assert not check_int((AnnotatedClass, "b"), i)
        assert not check_int((AnnotatedClass, "c"), i)
        assert not check_int((AnnotatedClass, "d"), i)
        assert not check_int((AnnotatedClass, "f"), i)

    assert check_int(str, 3)
    assert check_int(str, "3")
    with pytest.raises(ValueError):
        check_int(int, "3")


def test_u8_checked():
    u8_checked(0)
    u8_checked(12)
    u8_checked(123)
    try:
        u8_checked(-1)
        assert False, "u8_checked must fail with -1."
    except IntegerBoundError:
        pass
    try:
        u8_checked(256)
        assert False, "u8_checked must fail with 256."
    except IntegerBoundError:
        pass
