"""Bill and payment reminder CRUD endpoints."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_active_user
from app.database import get_db
from app.models.enums import ReminderStatus
from app.models.user import User
from app.routers._helpers import paginate
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.financial import ReminderCreate, ReminderResponse, ReminderUpdate
from app.services.reminder_service import ReminderService

router = APIRouter(prefix="/reminders", tags=["Reminders"])


def _service(db: AsyncSession = Depends(get_db)) -> ReminderService:
    return ReminderService(db)


@router.get("", response_model=PaginatedResponse[ReminderResponse])
async def list_reminders(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    status: Optional[ReminderStatus] = None,
    due_before: Optional[datetime] = None,
    current_user: User = Depends(get_current_active_user),
    service: ReminderService = Depends(_service),
) -> PaginatedResponse[ReminderResponse]:
    items, total = await service.list_reminders(
        current_user.id,
        page=page,
        page_size=page_size,
        status=status,
        due_before=due_before,
    )
    meta = paginate(total, page, page_size)
    return PaginatedResponse(items=items, **meta)


@router.post("", response_model=ReminderResponse, status_code=status.HTTP_201_CREATED)
async def create_reminder(
    body: ReminderCreate,
    current_user: User = Depends(get_current_active_user),
    service: ReminderService = Depends(_service),
) -> ReminderResponse:
    return await service.create_reminder(current_user.id, body)


@router.get("/{reminder_id}", response_model=ReminderResponse)
async def get_reminder(
    reminder_id: str,
    current_user: User = Depends(get_current_active_user),
    service: ReminderService = Depends(_service),
) -> ReminderResponse:
    return await service.get_reminder(current_user.id, reminder_id)


@router.patch("/{reminder_id}", response_model=ReminderResponse)
async def update_reminder(
    reminder_id: str,
    body: ReminderUpdate,
    current_user: User = Depends(get_current_active_user),
    service: ReminderService = Depends(_service),
) -> ReminderResponse:
    return await service.update_reminder(current_user.id, reminder_id, body)


@router.delete("/{reminder_id}", response_model=MessageResponse)
async def delete_reminder(
    reminder_id: str,
    current_user: User = Depends(get_current_active_user),
    service: ReminderService = Depends(_service),
) -> MessageResponse:
    await service.delete_reminder(current_user.id, reminder_id)
    return MessageResponse(message="Reminder deleted")
