"""Pure arithmetic logic for the calculator app.

No Flask or database coupling lives here so the core operations stay
unit-testable in isolation.
"""

OP_ADD = "add"
OP_SUBTRACT = "subtract"
OP_MULTIPLY = "multiply"
OP_DIVIDE = "divide"


def _add(a, b):
    return a + b


def _subtract(a, b):
    return a - b


def _multiply(a, b):
    return a * b


def _divide(a, b):
    if b == 0:
        raise ZeroDivisionError("division by zero")
    return a / b


OPERATIONS = {
    OP_ADD: _add,
    OP_SUBTRACT: _subtract,
    OP_MULTIPLY: _multiply,
    OP_DIVIDE: _divide,
}


def calculate(op, a, b):
    """Run a single arithmetic operation.

    Raises ValueError for an unknown op and ZeroDivisionError for a
    divide-by-zero.
    """
    operation = OPERATIONS.get(op)
    if operation is None:
        raise ValueError(f"unknown operation: {op}")
    return operation(a, b)
