"""Savings/debt goal CRUD endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_active_user
from app.database import get_db
from app.models.user import User
from app.routers._helpers import paginate
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.financial import GoalCreate, GoalResponse, GoalUpdate
from app.services.goal_service import GoalService, to_goal_response

router = APIRouter(prefix="/goals", tags=["Goals"])


def _service(db: AsyncSession = Depends(get_db)) -> GoalService:
    return GoalService(db)


@router.get("", response_model=PaginatedResponse[GoalResponse])
async def list_goals(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    completed: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    service: GoalService = Depends(_service),
) -> PaginatedResponse[GoalResponse]:
    items, total = await service.list_goals(
        current_user.id, page=page, page_size=page_size, completed=completed
    )
    meta = paginate(total, page, page_size)
    return PaginatedResponse(
        items=[to_goal_response(g) for g in items],
        **meta,
    )


@router.post("", response_model=GoalResponse, status_code=status.HTTP_201_CREATED)
async def create_goal(
    body: GoalCreate,
    current_user: User = Depends(get_current_active_user),
    service: GoalService = Depends(_service),
) -> GoalResponse:
    goal = await service.create_goal(current_user.id, body)
    return to_goal_response(goal)


@router.get("/{goal_id}", response_model=GoalResponse)
async def get_goal(
    goal_id: str,
    current_user: User = Depends(get_current_active_user),
    service: GoalService = Depends(_service),
) -> GoalResponse:
    goal = await service.get_goal(current_user.id, goal_id)
    return to_goal_response(goal)


@router.patch("/{goal_id}", response_model=GoalResponse)
async def update_goal(
    goal_id: str,
    body: GoalUpdate,
    current_user: User = Depends(get_current_active_user),
    service: GoalService = Depends(_service),
) -> GoalResponse:
    goal = await service.update_goal(current_user.id, goal_id, body)
    return to_goal_response(goal)


@router.delete("/{goal_id}", response_model=MessageResponse)
async def delete_goal(
    goal_id: str,
    current_user: User = Depends(get_current_active_user),
    service: GoalService = Depends(_service),
) -> MessageResponse:
    await service.delete_goal(current_user.id, goal_id)
    return MessageResponse(message="Goal deleted")
