"""Shared route dependencies.

Import the `Annotated` aliases in your routes instead of repeating `Depends(...)`:

    @router.get("/")
    def list_things(db: DbSession, page: Pagination): ...

When you add authentication, put `get_current_user` here on top of
`app.core.security.decode_token`.
"""

from typing import Annotated

from fastapi import Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.user_service import UserService, user_service

DbSession = Annotated[Session, Depends(get_db)]


class PaginationParams(BaseModel):
    skip: int = 0
    limit: int = 100


def get_pagination(
    skip: Annotated[int, Query(ge=0, description="Records to skip")] = 0,
    limit: Annotated[int, Query(ge=1, le=200, description="Max records to return")] = 100,
) -> PaginationParams:
    return PaginationParams(skip=skip, limit=limit)


Pagination = Annotated[PaginationParams, Depends(get_pagination)]


def get_user_service() -> UserService:
    """Overridable in tests via `app.dependency_overrides`."""
    return user_service


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
