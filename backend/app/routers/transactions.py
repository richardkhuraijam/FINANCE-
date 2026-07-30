"""Transaction CRUD endpoints — JWT required, user-scoped."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_active_user
from app.database import get_db
from app.models.enums import TransactionType
from app.models.user import User
from app.routers._helpers import paginate
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.financial import TransactionCreate, TransactionResponse, TransactionUpdate
from app.services.transaction_service import TransactionService

router = APIRouter(prefix="/transactions", tags=["Transactions"])


def _service(db: AsyncSession = Depends(get_db)) -> TransactionService:
    return TransactionService(db)


@router.get("", response_model=PaginatedResponse[TransactionResponse])
async def list_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    account_id: Optional[str] = None,
    category: Optional[str] = None,
    transaction_type: Optional[TransactionType] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    service: TransactionService = Depends(_service),
) -> PaginatedResponse[TransactionResponse]:
    items, total = await service.list_transactions(
        current_user.id,
        page=page,
        page_size=page_size,
        account_id=account_id,
        category=category,
        transaction_type=transaction_type,
        date_from=date_from,
        date_to=date_to,
    )
    meta = paginate(total, page, page_size)
    return PaginatedResponse(items=items, **meta)


@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    body: TransactionCreate,
    current_user: User = Depends(get_current_active_user),
    service: TransactionService = Depends(_service),
) -> TransactionResponse:
    return await service.create_transaction(current_user.id, body)


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_active_user),
    service: TransactionService = Depends(_service),
) -> TransactionResponse:
    return await service.get_transaction(current_user.id, transaction_id)


@router.patch("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
    transaction_id: str,
    body: TransactionUpdate,
    current_user: User = Depends(get_current_active_user),
    service: TransactionService = Depends(_service),
) -> TransactionResponse:
    return await service.update_transaction(current_user.id, transaction_id, body)


@router.delete("/{transaction_id}", response_model=MessageResponse)
async def delete_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_active_user),
    service: TransactionService = Depends(_service),
) -> MessageResponse:
    await service.delete_transaction(current_user.id, transaction_id)
    return MessageResponse(message="Transaction deleted")
