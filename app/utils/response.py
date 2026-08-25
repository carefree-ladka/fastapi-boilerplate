"""Helpers for building the standard response envelope."""

from typing import Any


def success(data: Any = None, message: str = "Success") -> dict[str, Any]:
    """Shape a successful payload.

    Pair it with `response_model=ApiResponse[YourSchema]` on the route so the
    OpenAPI docs match what is actually returned.
    """
    return {"success": True, "message": message, "data": data}


def error(message: str, errors: list[dict] | None = None) -> dict[str, Any]:
    """Shape a failure payload. Used by the exception handlers in `app.main`."""
    payload: dict[str, Any] = {"success": False, "message": message}
    if errors is not None:
        payload["errors"] = errors
    return payload
