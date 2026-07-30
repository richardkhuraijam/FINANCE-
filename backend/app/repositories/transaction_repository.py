"""Transaction data access — user-scoped with optional filters."""

from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import TransactionType
from app.models.financial import Transaction


class TransactionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: str, transaction_id: str) -> Optional[Transaction]:
        result = await self.session.execute(
            select(Transaction).where(
                Transaction.id == transaction_id,
                Transaction.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        user_id: str,
        *,
        skip: int = 0,
        limit: int = 50,
        account_id: Optional[str] = None,
        category: Optional[str] = None,
        transaction_type: Optional[TransactionType] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
    ) -> tuple[list[Transaction], int]:
        query = select(Transaction).where(Transaction.user_id == user_id)
        if account_id:
            query = query.where(Transaction.account_id == account_id)
        if category:
            query = query.where(Transaction.category == category)
        if transaction_type:
            query = query.where(Transaction.transaction_type == transaction_type)
        if date_from:
            query = query.where(Transaction.transaction_date >= date_from)
        if date_to:
            query = query.where(Transaction.transaction_date <= date_to)

        count_q = select(func.count()).select_from(query.subquery())
        total = (await self.session.execute(count_q)).scalar_one()
        result = await self.session.execute(
            query.order_by(Transaction.transaction_date.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all()), total

    async def sum_expenses_by_category(
        self,
        user_id: str,
        category: str,
        date_from: date,
        date_to: date,
    ) -> Decimal:
        """Sum expense amounts for a category within a date range (for budget tracking)."""
        result = await self.session.execute(
            select(func.coalesce(func.sum(Transaction.amount), 0)).where(
                Transaction.user_id == user_id,
                Transaction.category == category,
                Transaction.transaction_type == TransactionType.EXPENSE,
                Transaction.transaction_date >= date_from,
                Transaction.transaction_date <= date_to,
            )
        )
        return Decimal(str(result.scalar_one()))

    async def create(self, user_id: str, **fields: object) -> Transaction:
        txn = Transaction(user_id=user_id, **fields)
        self.session.add(txn)
        await self.session.flush()
        await self.session.refresh(txn)
        return txn

    async def update(self, txn: Transaction, **fields: object) -> Transaction:
        for key, value in fields.items():
            if value is not None:
                setattr(txn, key, value)
        await self.session.flush()
        await self.session.refresh(txn)
        return txn

    async def delete(self, txn: Transaction) -> None:
        await self.session.delete(txn)
        await self.session.flush()
