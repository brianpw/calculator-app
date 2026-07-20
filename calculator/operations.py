"""Arithmetic operations supported by the calculator.

The set of valid operation names is defined once, as the keys of
:data:`OPERATIONS`. Route code and validation both read that single
mapping rather than repeating the names as literals.
"""

from typing import Callable, Dict, Tuple

# Message returned to clients when a division by zero is attempted. The
# spec pins this exact wording, so it lives in one constant.
DIVISION_BY_ZERO_MESSAGE = "division by zero"


class UnknownOperationError(ValueError):
    """Raised when an operation name is not one the calculator supports."""


class DivisionByZeroError(ValueError):
    """Raised when a divide operation is given a zero divisor."""


def add(a: float, b: float) -> float:
    """
    Add two operands.

    Parameters:
    a (float): Left operand.
    b (float): Right operand.

    Returns:
    float: The sum of a and b.

    Example:
    >>> add(2.0, 3.0)
    5.0
    """
    return a + b


def subtract(a: float, b: float) -> float:
    """
    Subtract the right operand from the left one.

    Parameters:
    a (float): Left operand.
    b (float): Right operand.

    Returns:
    float: The difference a - b.
    """
    return a - b


def multiply(a: float, b: float) -> float:
    """
    Multiply two operands.

    Parameters:
    a (float): Left operand.
    b (float): Right operand.

    Returns:
    float: The product of a and b.
    """
    return a * b


def divide(a: float, b: float) -> float:
    """
    Divide the left operand by the right one.

    Parameters:
    a (float): Dividend.
    b (float): Divisor.

    Returns:
    float: The quotient a / b.

    Raises:
    DivisionByZeroError: If b is zero.
    """
    if b == 0:
        raise DivisionByZeroError(DIVISION_BY_ZERO_MESSAGE)
    return a / b


# The single source of truth for which operations exist. Adding an entry
# here is all that is needed to expose a new operation through the API.
OPERATIONS: Dict[str, Callable[[float, float], float]] = {
    "add": add,
    "subtract": subtract,
    "multiply": multiply,
    "divide": divide,
}

# Names in declaration order, for error messages and UI rendering.
OPERATION_NAMES: Tuple[str, ...] = tuple(OPERATIONS)


def apply_operation(op: str, a: float, b: float) -> float:
    """
    Run the named operation against the two operands.

    Parameters:
    op (str): Name of the operation, one of OPERATION_NAMES.
    a (float): Left operand.
    b (float): Right operand.

    Returns:
    float: The result, always a float.

    Raises:
    UnknownOperationError: If op is not a supported operation name.
    DivisionByZeroError: If op is "divide" and b is zero.

    Example:
    >>> apply_operation("multiply", 4.0, 2.5)
    10.0
    """
    try:
        operation = OPERATIONS[op]
    except KeyError:
        supported = ", ".join(OPERATION_NAMES)
        raise UnknownOperationError(
            f"unknown operation: {op!r}; expected one of {supported}"
        ) from None

    return float(operation(a, b))
