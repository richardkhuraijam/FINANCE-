"""Savings and debt goal CRUD."""

from decimal import Decimal
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.financial import Goal
from app.repositories.goal_repository import GoalRepository
from app.schemas.financial import GoalCreate, GoalResponse, GoalUpdate


def goal_progress_percent(goal: Goal) -> float:
    target = Decimal(str(goal.target_amount))
    current = Decimal(str(goal.current_amount))
    if target <= 0:
        return 0.0
    return round(float(current / target * 100), 2)


def to_goal_response(goal: Goal) -> GoalResponse:
    resp = GoalResponse.model_validate(goal)
    return resp.model_copy(update={"progress_percent": goal_progress_percent(goal)})


class GoalService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = GoalRepository(session)

    async def list_goals(
        self,
        user_id: str,
        *,
        page: int = 1,
        page_size: int = 50,
        completed: Optional[bool] = None,
    ) -> tuple[list[Goal], int]:
        skip = (page - 1) * page_size
        return await self.repo.list_for_user(user_id, skip=skip, limit=page_size, completed=completed)

    async def get_goal(self, user_id: str, goal_id: str) -> Goal:
        goal = await self.repo.get_by_id(user_id, goal_id)
        if goal is None:
            raise NotFoundError("Goal", goal_id)
        return goal

    async def create_goal(self, user_id: str, data: GoalCreate) -> Goal:
        fields = data.model_dump()
        if fields["current_amount"] >= fields["target_amount"]:
            fields["is_completed"] = True
        return await self.repo.create(user_id, **fields)

    async def update_goal(self, user_id: str, goal_id: str, data: GoalUpdate) -> Goal:
        goal = await self.get_goal(user_id, goal_id)
        fields = data.model_dump(exclude_unset=True)
        if "current_amount" in fields or "target_amount" in fields:
            current = fields.get("current_amount", goal.current_amount)
            target = fields.get("target_amount", goal.target_amount)
            if current >= target:
                fields["is_completed"] = True
        return await self.repo.update(goal, **fields)

    async def delete_goal(self, user_id: str, goal_id: str) -> None:
        goal = await self.get_goal(user_id, goal_id)
        await self.repo.delete(goal)
