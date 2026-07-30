"""User data access."""

from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import UserRole
from app.models.user import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: str) -> Optional[User]:
        result = await self.session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        normalized = email.strip().lower()
        result = await self.session.execute(select(User).where(User.email == normalized))
        return result.scalar_one_or_none()

    async def create(
        self,
        *,
        email: str,
        hashed_password: str,
        full_name: Optional[str] = None,
        role: UserRole = UserRole.CUSTOMER,
        consent_data_processing: bool = False,
        consent_ai_analysis: bool = False,
    ) -> User:
        user = User(
            email=email.strip().lower(),
            hashed_password=hashed_password,
            full_name=full_name,
            role=role,
            consent_data_processing=consent_data_processing,
            consent_ai_analysis=consent_ai_analysis,
        )
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def list_users(self, *, skip: int = 0, limit: int = 100) -> tuple[list[User], int]:
        count_result = await self.session.execute(select(func.count()).select_from(User))
        total = count_result.scalar_one()

        result = await self.session.execute(
            select(User).order_by(User.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all()), total

    async def update_role(self, user: User, role: UserRole) -> User:
        user.role = role
        await self.session.flush()
        await self.session.refresh(user)
        return user
