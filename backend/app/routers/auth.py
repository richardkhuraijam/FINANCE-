"""Authentication endpoints: register, login, refresh, logout."""

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, get_settings
from app.core.deps import get_client_ip, get_current_active_user
from app.database import get_db
from app.models.user import User
from app.schemas.auth import (
    TokenRefreshRequest,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.schemas.common import MessageResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _auth_service(
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthService:
    return AuthService(db, settings)


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new customer account",
)
async def register(
    body: UserRegisterRequest,
    service: AuthService = Depends(_auth_service),
) -> TokenResponse:
    _, tokens = await service.register(body)
    return tokens


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate with email and password",
)
async def login(
    body: UserLoginRequest,
    request: Request,
    service: AuthService = Depends(_auth_service),
) -> TokenResponse:
    _, tokens = await service.login(
        body.email,
        body.password,
        user_agent=request.headers.get("User-Agent"),
        ip_address=get_client_ip(request),
    )
    return tokens


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Rotate refresh token and issue new access token",
)
async def refresh_tokens(
    body: TokenRefreshRequest,
    request: Request,
    service: AuthService = Depends(_auth_service),
) -> TokenResponse:
    return await service.refresh(
        body.refresh_token,
        user_agent=request.headers.get("User-Agent"),
        ip_address=get_client_ip(request),
    )


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Revoke a refresh token (logout current session)",
)
async def logout(
    body: TokenRefreshRequest,
    service: AuthService = Depends(_auth_service),
) -> MessageResponse:
    await service.logout(body.refresh_token)
    return MessageResponse(message="Logged out successfully")


@router.post(
    "/logout-all",
    response_model=MessageResponse,
    summary="Revoke all refresh tokens for the current user",
)
async def logout_all(
    current_user: User = Depends(get_current_active_user),
    service: AuthService = Depends(_auth_service),
) -> MessageResponse:
    await service.logout_all_devices(current_user.id)
    return MessageResponse(message="All sessions revoked")


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get the authenticated user's profile",
)
async def get_me(current_user: User = Depends(get_current_active_user)) -> User:
    return current_user
