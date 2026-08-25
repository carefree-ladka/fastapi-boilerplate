"""User routes.

Routes stay thin: validate input, call the service, shape the response.
"""

from typing import Annotated

from fastapi import APIRouter, Path, status

from app.api.deps import DbSession, Pagination, UserServiceDep
from app.schemas.common import ApiResponse
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.utils.response import success

router = APIRouter(prefix="/users", tags=["Users"])

UserId = Annotated[int, Path(ge=1, description="User primary key")]


@router.get("", response_model=ApiResponse[list[UserResponse]], summary="List users")
def list_users(db: DbSession, service: UserServiceDep, page: Pagination):
    users = service.list_users(db, skip=page.skip, limit=page.limit)
    return success(users, "Users fetched")


@router.get("/{user_id}", response_model=ApiResponse[UserResponse], summary="Get one user")
def get_user(user_id: UserId, db: DbSession, service: UserServiceDep):
    user = service.get_user(db, user_id)
    return success(user, "User fetched")


@router.post(
    "",
    response_model=ApiResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a user",
)
def create_user(payload: UserCreate, db: DbSession, service: UserServiceDep):
    user = service.create_user(db, payload)
    return success(user, "User created")


@router.patch("/{user_id}", response_model=ApiResponse[UserResponse], summary="Update a user")
def update_user(user_id: UserId, payload: UserUpdate, db: DbSession, service: UserServiceDep):
    user = service.update_user(db, user_id, payload)
    return success(user, "User updated")


@router.delete("/{user_id}", response_model=ApiResponse[None], summary="Delete a user")
def delete_user(user_id: UserId, db: DbSession, service: UserServiceDep):
    service.delete_user(db, user_id)
    return success(None, "User deleted")
