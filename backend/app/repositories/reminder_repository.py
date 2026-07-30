"""Bill and payment reminder data access."""

from datetime import datetime
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import ReminderStatus
from app.models.financial import Reminder


class ReminderRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: str, reminder_id: str) -> Optional[Reminder]:
        result = await self.session.execute(
            select(Reminder).where(Reminder.id == reminder_id, Reminder.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        user_id: str,
        *,
        skip: int = 0,
        limit: int = 50,
        status: Optional[ReminderStatus] = None,
        due_before: Optional[datetime] = None,
    ) -> tuple[list[Reminder], int]:
        query = select(Reminder).where(Reminder.user_id == user_id)
        if status:
            query = query.where(Reminder.status == status)
        if due_before:
            query = query.where(Reminder.due_date <= due_before)
        total = (await self.session.execute(select(func.count()).select_from(query.subquery()))).scalar_one()
        result = await self.session.execute(
            query.order_by(Reminder.due_date.asc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all()), total

    async def create(self, user_id: str, **fields: object) -> Reminder:
        reminder = Reminder(user_id=user_id, **fields)
        self.session.add(reminder)
        await self.session.flush()
        await self.session.refresh(reminder)
        return reminder

    async def update(self, reminder: Reminder, **fields: object) -> Reminder:
        for key, value in fields.items():
            if value is not None:
                setattr(reminder, key, value)
        await self.session.flush()
        await self.session.refresh(reminder)
        return reminder

    async def delete(self, reminder: Reminder) -> None:
        await self.session.delete(reminder)
        await self.session.flush()
