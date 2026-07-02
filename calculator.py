"""Pure arithmetic logic — no Flask, no database imports."""

OPERATIONS = frozenset({"add", "subtract", "multiply", "divide"})


def calculate(op: str, a: float, b: float) -> float:
    """Perform a binary arithmetic operation and return the result.

    Args:
        op: One of "add", "subtract", "multiply", "divide".
        a: Left-hand operand.
        b: Right-hand operand.

    Returns:
        The result of the operation as a float.

    Raises:
        ValueError: If op is "divide" and b is zero.
        ValueError: If op is not a recognised operation.
    """
    if op not in OPERATIONS:
        raise ValueError("unknown operation")

    if op == "add":
        return float(a + b)
    if op == "subtract":
        return float(a - b)
    if op == "multiply":
        return float(a * b)
    if op == "divide":
        if b == 0:
            raise ValueError("division by zero")
        return float(a / b)
