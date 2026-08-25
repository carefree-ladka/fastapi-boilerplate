"""Framework-agnostic application errors.

Services and repositories raise these instead of `fastapi.HTTPException`, which keeps
the business layers free of HTTP concerns. `app.main` registers a handler that turns
them into the standard JSON envelope.
"""

from http import HTTPStatus


class AppError(Exception):
    """Base class for expected, client-facing failures."""

    status_code: int = HTTPStatus.INTERNAL_SERVER_ERROR
    message: str = "Something went wrong"

    def __init__(self, message: str | None = None, *, status_code: int | None = None) -> None:
        if message is not None:
            self.message = message
        if status_code is not None:
            self.status_code = status_code
        super().__init__(self.message)


class BadRequestError(AppError):
    status_code = HTTPStatus.BAD_REQUEST
    message = "Bad request"


class UnauthorizedError(AppError):
    status_code = HTTPStatus.UNAUTHORIZED
    message = "Not authenticated"


class ForbiddenError(AppError):
    status_code = HTTPStatus.FORBIDDEN
    message = "Not enough permissions"


class NotFoundError(AppError):
    status_code = HTTPStatus.NOT_FOUND
    message = "Resource not found"


class ConflictError(AppError):
    status_code = HTTPStatus.CONFLICT
    message = "Resource already exists"
