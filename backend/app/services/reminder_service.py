"""Bill and payment reminder CRUD."""

from datetime import datetime
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.enums import ReminderStatus
from app.models.financial import Reminder
from app.repositories.reminder_repository import ReminderRepository
from app.schemas.financial import ReminderCreate, ReminderUpdate


class ReminderService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = ReminderRepository(session)

    async def list_reminders(
        self,
        user_id: str,
        *,
        page: int = 1,
        page_size: int = 50,
        status: Optional[ReminderStatus] = None,
        due_before: Optional[datetime] = None,
    ) -> tuple[list[Reminder], int]:
        skip = (page - 1) * page_size
        return await self.repo.list_for_user(
            user_id, skip=skip, limit=page_size, status=status, due_before=due_before
        )

    async def get_reminder(self, user_id: str, reminder_id: str) -> Reminder:
        reminder = await self.repo.get_by_id(user_id, reminder_id)
        if reminder is None:
            raise NotFoundError("Reminder", reminder_id)
        return reminder

    async def create_reminder(self, user_id: str, data: ReminderCreate) -> Reminder:
        return await self.repo.create(user_id, **data.model_dump())

    async def update_reminder(self, user_id: str, reminder_id: str, data: ReminderUpdate) -> Reminder:
        reminder = await self.get_reminder(user_id, reminder_id)
        return await self.repo.update(reminder, **data.model_dump(exclude_unset=True))

    async def delete_reminder(self, user_id: str, reminder_id: str) -> None:
        reminder = await self.get_reminder(user_id, reminder_id)
        await self.repo.delete(reminder)
