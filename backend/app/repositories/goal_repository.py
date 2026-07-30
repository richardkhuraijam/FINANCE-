"""Savings/debt/emergency-fund goal data access."""

from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.financial import Goal


class GoalRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: str, goal_id: str) -> Optional[Goal]:
        result = await self.session.execute(
            select(Goal).where(Goal.id == goal_id, Goal.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        user_id: str,
        *,
        skip: int = 0,
        limit: int = 50,
        completed: Optional[bool] = None,
    ) -> tuple[list[Goal], int]:
        query = select(Goal).where(Goal.user_id == user_id)
        if completed is not None:
            query = query.where(Goal.is_completed.is_(completed))
        total = (await self.session.execute(select(func.count()).select_from(query.subquery()))).scalar_one()
        result = await self.session.execute(
            query.order_by(Goal.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all()), total

    async def create(self, user_id: str, **fields: object) -> Goal:
        goal = Goal(user_id=user_id, **fields)
        self.session.add(goal)
        await self.session.flush()
        await self.session.refresh(goal)
        return goal

    async def update(self, goal: Goal, **fields: object) -> Goal:
        for key, value in fields.items():
            if value is not None:
                setattr(goal, key, value)
        await self.session.flush()
        await self.session.refresh(goal)
        return goal

    async def delete(self, goal: Goal) -> None:
        await self.session.delete(goal)
        await self.session.flush()
