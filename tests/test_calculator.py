"""Unit tests for calculator.py — pure arithmetic, no Flask, no DB."""

import pytest

from calculator import calculate


def test_add():
    assert calculate("add", 2, 3) == 5.0


def test_subtract():
    assert calculate("subtract", 10, 4) == 6.0


def test_multiply():
    assert calculate("multiply", 3, 4) == 12.0


def test_divide():
    assert calculate("divide", 10, 2) == 5.0


def test_divide_by_zero():
    with pytest.raises(ValueError, match="division by zero"):
        calculate("divide", 5, 0)


def test_unknown_op():
    with pytest.raises(ValueError, match="unknown operation"):
        calculate("power", 2, 3)


def test_float_inputs():
    assert calculate("add", 1.5, 2.5) == 4.0


def test_negative_inputs():
    assert calculate("subtract", -3, -7) == 4.0
