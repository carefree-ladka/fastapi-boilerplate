"""Shared response schemas."""

from pydantic import BaseModel


class ApiResponse[DataT](BaseModel):
    """Standard success envelope: `{success, message, data}`.

    Used as the `response_model` on routes so the OpenAPI schema stays accurate,
    e.g. `response_model=ApiResponse[UserResponse]`.
    """

    success: bool = True
    message: str = "Success"
    data: DataT | None = None


class ErrorResponse(BaseModel):
    """Standard failure envelope returned by the exception handlers."""

    success: bool = False
    message: str = "Something went wrong"
    errors: list[dict] | None = None
