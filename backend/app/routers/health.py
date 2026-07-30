"""Health and readiness endpoints."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import __version__
from app.config import Settings, get_settings
from app.core.exceptions import AppException
from app.database import check_database_connection, get_db
from app.schemas.common import HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Liveness check",
    description="Returns application status. Does not require database connectivity.",
)
async def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        version=__version__,
        database="not_checked",
    )


@router.get(
    "/health/ready",
    response_model=HealthResponse,
    summary="Readiness check",
    description="Verifies Postgres connectivity before accepting traffic.",
    responses={503: {"description": "Database unavailable"}},
)
async def readiness(
    settings: Settings = Depends(get_settings),
    _db: AsyncSession = Depends(get_db),
) -> HealthResponse:
    try:
        await check_database_connection()
    except Exception as exc:
        raise AppException(
            "Database connection failed",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            code="database_unavailable",
        ) from exc

    return HealthResponse(
        status="ok",
        app=settings.app_name,
        version=__version__,
        database="connected",
    )
