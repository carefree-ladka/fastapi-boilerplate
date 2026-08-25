"""Business logic for users.

Rules and validation live here. This layer raises `AppError` subclasses rather than
`HTTPException`, so it stays reusable outside of a request (CLI jobs, workers, tests).
"""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.user import User
from app.repositories.user_repository import UserRepository, user_repository
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    def __init__(self, repository: UserRepository | None = None) -> None:
        # Injectable so tests can swap in a fake repository.
        self.repository = repository or user_repository

    def list_users(self, db: Session, *, skip: int = 0, limit: int = 100) -> list[User]:
        return self.repository.get_all(db, skip=skip, limit=limit)

    def get_user(self, db: Session, user_id: int) -> User:
        user = self.repository.get_by_id(db, user_id)
        if user is None:
            raise NotFoundError(f"User {user_id} not found")
        return user

    def create_user(self, db: Session, payload: UserCreate) -> User:
        if self.repository.get_by_email(db, payload.email):
            raise ConflictError(f"A user with email {payload.email} already exists")
        return self.repository.create(db, payload.model_dump())

    def update_user(self, db: Session, user_id: int, payload: UserUpdate) -> User:
        user = self.get_user(db, user_id)

        changes = payload.model_dump(exclude_unset=True)
        if not changes:
            return user

        new_email = changes.get("email")
        if new_email and new_email != user.email:
            if self.repository.get_by_email(db, new_email):
                raise ConflictError(f"A user with email {new_email} already exists")

        return self.repository.update(db, user, changes)

    def delete_user(self, db: Session, user_id: int) -> None:
        user = self.get_user(db, user_id)
        self.repository.delete(db, user)


user_service = UserService()
