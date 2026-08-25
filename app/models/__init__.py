"""ORM models.

Import every model here. Alembic's autogenerate only sees tables that have been
registered on `Base.metadata`, which happens at import time.
"""

from app.models.base import Base, TimestampMixin
from app.models.user import User

__all__ = ["Base", "TimestampMixin", "User"]
