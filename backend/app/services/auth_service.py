"""Authentication business logic: register, login, refresh, logout."""

from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    refresh_token_expires_at,
    verify_password,
)
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse, UserRegisterRequest


class AuthService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self.session = session
        self.settings = settings
        self.users = UserRepository(session)
        self.refresh_tokens = RefreshTokenRepository(session)

    async def register(self, data: UserRegisterRequest) -> tuple[User, TokenResponse]:
        existing = await self.users.get_by_email(data.email)
        if existing:
            raise ConflictError("Email already registered")

        user = await self.users.create(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
            role=UserRole.CUSTOMER,
            consent_data_processing=data.consent_data_processing,
            consent_ai_analysis=data.consent_ai_analysis,
        )
        tokens = await self._issue_token_pair(user)
        return user, tokens

    async def login(
        self,
        email: str,
        password: str,
        *,
        user_agent: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> tuple[User, TokenResponse]:
        user = await self.users.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedError("Account is deactivated")
        if user.data_deletion_requested_at is not None:
            raise UnauthorizedError("Account is pending deletion")

        tokens = await self._issue_token_pair(user, user_agent=user_agent, ip_address=ip_address)
        return user, tokens

    async def refresh(
        self,
        refresh_token: str,
        *,
        user_agent: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> TokenResponse:
        token_hash = hash_refresh_token(refresh_token)
        stored = await self.refresh_tokens.get_valid_by_hash(token_hash)
        if stored is None:
            raise UnauthorizedError("Invalid or expired refresh token")

        user = await self.users.get_by_id(stored.user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("User account unavailable")

        await self.refresh_tokens.revoke(stored)
        return await self._issue_token_pair(user, user_agent=user_agent, ip_address=ip_address)

    async def logout(self, refresh_token: str) -> None:
        token_hash = hash_refresh_token(refresh_token)
        stored = await self.refresh_tokens.get_valid_by_hash(token_hash)
        if stored is not None:
            await self.refresh_tokens.revoke(stored)

    async def logout_all_devices(self, user_id: str) -> None:
        await self.refresh_tokens.revoke_all_for_user(user_id)

    async def _issue_token_pair(
        self,
        user: User,
        *,
        user_agent: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> TokenResponse:
        access = create_access_token(
            user_id=user.id,
            email=user.email,
            role=user.role,
            settings=self.settings,
        )
        opaque_refresh = generate_refresh_token()
        await self.refresh_tokens.create(
            user_id=user.id,
            token_hash=hash_refresh_token(opaque_refresh),
            expires_at=refresh_token_expires_at(self.settings),
            user_agent=user_agent,
            ip_address=ip_address,
        )
        return TokenResponse(
            access_token=access,
            refresh_token=opaque_refresh,
            expires_in=self.settings.access_token_expire_minutes * 60,
        )
