"""Account CRUD endpoints — JWT required, user-scoped."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_active_user
from app.database import get_db
from app.models.user import User
from app.routers._helpers import paginate
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.financial import AccountCreate, AccountResponse, AccountUpdate
from app.services.account_service import AccountService

router = APIRouter(prefix="/accounts", tags=["Accounts"])


def _service(db: AsyncSession = Depends(get_db)) -> AccountService:
    return AccountService(db)


@router.get("", response_model=PaginatedResponse[AccountResponse])
async def list_accounts(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    active_only: bool = False,
    current_user: User = Depends(get_current_active_user),
    service: AccountService = Depends(_service),
) -> PaginatedResponse[AccountResponse]:
    items, total = await service.list_accounts(
        current_user.id, page=page, page_size=page_size, active_only=active_only
    )
    meta = paginate(total, page, page_size)
    return PaginatedResponse(items=items, **meta)


@router.post("", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    body: AccountCreate,
    current_user: User = Depends(get_current_active_user),
    service: AccountService = Depends(_service),
) -> AccountResponse:
    return await service.create_account(current_user.id, body)


@router.get("/{account_id}", response_model=AccountResponse)
async def get_account(
    account_id: str,
    current_user: User = Depends(get_current_active_user),
    service: AccountService = Depends(_service),
) -> AccountResponse:
    return await service.get_account(current_user.id, account_id)


@router.patch("/{account_id}", response_model=AccountResponse)
async def update_account(
    account_id: str,
    body: AccountUpdate,
    current_user: User = Depends(get_current_active_user),
    service: AccountService = Depends(_service),
) -> AccountResponse:
    return await service.update_account(current_user.id, account_id, body)


@router.delete("/{account_id}", response_model=MessageResponse)
async def delete_account(
    account_id: str,
    current_user: User = Depends(get_current_active_user),
    service: AccountService = Depends(_service),
) -> MessageResponse:
    await service.delete_account(current_user.id, account_id)
    return MessageResponse(message="Account deleted")
