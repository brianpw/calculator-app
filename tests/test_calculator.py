"""Unit tests for the pure arithmetic logic."""

import pytest

from calculator import calculate


def test_add():
    assert calculate("add", 2, 3) == 5
    assert calculate("add", -4, 1.5) == -2.5


def test_subtract():
    assert calculate("subtract", 10, 4) == 6
    assert calculate("subtract", -2, -5) == 3


def test_multiply():
    assert calculate("multiply", 3, 4) == 12
    assert calculate("multiply", -2, 2.5) == -5


def test_divide():
    assert calculate("divide", 9, 3) == 3
    assert calculate("divide", 5, 2) == 2.5


def test_divide_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        calculate("divide", 1, 0)


def test_unknown_operation_raises():
    with pytest.raises(ValueError):
        calculate("modulo", 1, 2)
