"""Liveness and readiness endpoints."""

from fastapi import APIRouter, status
from sqlalchemy import text

from app.api.deps import DbSession
from app.core.config import settings
from app.core.exceptions import AppError

router = APIRouter(tags=["Health"])


@router.get("/health", summary="Liveness probe")
def health() -> dict[str, str]:
    return {
        "status": "OK",
        "app": settings.APP_NAME,
        "env": settings.APP_ENV,
    }


@router.get(
    "/health/db",
    summary="Readiness probe - verifies the database is reachable",
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database unreachable"}},
)
def health_db(db: DbSession) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001 - deliberately re-raised as a 503
        raise AppError(
            "Database unreachable",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        ) from exc

    return {"status": "OK", "database": "reachable"}
