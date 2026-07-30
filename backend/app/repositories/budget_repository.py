"""Budget data access."""

from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.financial import Budget


class BudgetRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: str, budget_id: str) -> Optional[Budget]:
        result = await self.session.execute(
            select(Budget).where(Budget.id == budget_id, Budget.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        user_id: str,
        *,
        skip: int = 0,
        limit: int = 50,
        active_only: bool = False,
    ) -> tuple[list[Budget], int]:
        query = select(Budget).where(Budget.user_id == user_id)
        if active_only:
            query = query.where(Budget.is_active.is_(True))
        total = (await self.session.execute(select(func.count()).select_from(query.subquery()))).scalar_one()
        result = await self.session.execute(
            query.order_by(Budget.start_date.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all()), total

    async def create(self, user_id: str, **fields: object) -> Budget:
        budget = Budget(user_id=user_id, **fields)
        self.session.add(budget)
        await self.session.flush()
        await self.session.refresh(budget)
        return budget

    async def update(self, budget: Budget, **fields: object) -> Budget:
        for key, value in fields.items():
            if value is not None:
                setattr(budget, key, value)
        await self.session.flush()
        await self.session.refresh(budget)
        return budget

    async def delete(self, budget: Budget) -> None:
        await self.session.delete(budget)
        await self.session.flush()
