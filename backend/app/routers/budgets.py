"""Budget CRUD and spending summary endpoints."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_active_user
from app.database import get_db
from app.models.user import User
from app.routers._helpers import paginate
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.financial import (
    BudgetCreate,
    BudgetResponse,
    BudgetSummaryResponse,
    BudgetUpdate,
)
from app.services.budget_service import BudgetService

router = APIRouter(prefix="/budgets", tags=["Budgets"])


def _service(db: AsyncSession = Depends(get_db)) -> BudgetService:
    return BudgetService(db)


@router.get("", response_model=PaginatedResponse[BudgetResponse])
async def list_budgets(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    active_only: bool = False,
    current_user: User = Depends(get_current_active_user),
    service: BudgetService = Depends(_service),
) -> PaginatedResponse[BudgetResponse]:
    items, total = await service.list_budgets(
        current_user.id, page=page, page_size=page_size, active_only=active_only
    )
    meta = paginate(total, page, page_size)
    return PaginatedResponse(items=items, **meta)


@router.post("", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED)
async def create_budget(
    body: BudgetCreate,
    current_user: User = Depends(get_current_active_user),
    service: BudgetService = Depends(_service),
) -> BudgetResponse:
    return await service.create_budget(current_user.id, body)


@router.get("/{budget_id}", response_model=BudgetResponse)
async def get_budget(
    budget_id: str,
    current_user: User = Depends(get_current_active_user),
    service: BudgetService = Depends(_service),
) -> BudgetResponse:
    return await service.get_budget(current_user.id, budget_id)


@router.get("/{budget_id}/summary", response_model=BudgetSummaryResponse)
async def get_budget_summary(
    budget_id: str,
    current_user: User = Depends(get_current_active_user),
    service: BudgetService = Depends(_service),
) -> BudgetSummaryResponse:
    return await service.get_summary(current_user.id, budget_id)


@router.patch("/{budget_id}", response_model=BudgetResponse)
async def update_budget(
    budget_id: str,
    body: BudgetUpdate,
    current_user: User = Depends(get_current_active_user),
    service: BudgetService = Depends(_service),
) -> BudgetResponse:
    return await service.update_budget(current_user.id, budget_id, body)


@router.delete("/{budget_id}", response_model=MessageResponse)
async def delete_budget(
    budget_id: str,
    current_user: User = Depends(get_current_active_user),
    service: BudgetService = Depends(_service),
) -> MessageResponse:
    await service.delete_budget(current_user.id, budget_id)
    return MessageResponse(message="Budget deleted")
