"""Lambda handler for the `add` tool exposed through the AgentCore Gateway.

The gateway passes the tool arguments as the event, for example {"a": 17, "b": 25}.
"""

from numbers import Real
from typing import Any


class ToolInputError(ValueError):
    """Raised when the tool arguments are missing or not numbers."""


def _number(event: dict[str, Any], key: str) -> float | int:
    if key not in event:
        raise ToolInputError(f"Missing required argument '{key}'")
    value = event[key]
    # bool is a subclass of int; reject it so True + 1 is not treated as 2.
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ToolInputError(f"Argument '{key}' must be a number")
    return value


def add(a: float | int, b: float | int) -> float | int:
    return a + b


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    try:
        a = _number(event, "a")
        b = _number(event, "b")
    except ToolInputError as error:
        return {"error": str(error)}
    return {"result": add(a, b)}
