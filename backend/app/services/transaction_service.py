"""Transaction CRUD with automatic account balance adjustments."""

from datetime import date
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.enums import TransactionType
from app.models.financial import Transaction
from app.repositories.account_repository import AccountRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.financial import TransactionCreate, TransactionUpdate
from app.services.transaction_balance import transaction_balance_delta


class TransactionService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = TransactionRepository(session)
        self.accounts = AccountRepository(session)

    async def list_transactions(
        self,
        user_id: str,
        *,
        page: int = 1,
        page_size: int = 50,
        account_id: Optional[str] = None,
        category: Optional[str] = None,
        transaction_type: Optional[TransactionType] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
    ) -> tuple[list[Transaction], int]:
        skip = (page - 1) * page_size
        return await self.repo.list_for_user(
            user_id,
            skip=skip,
            limit=page_size,
            account_id=account_id,
            category=category,
            transaction_type=transaction_type,
            date_from=date_from,
            date_to=date_to,
        )

    async def get_transaction(self, user_id: str, transaction_id: str) -> Transaction:
        txn = await self.repo.get_by_id(user_id, transaction_id)
        if txn is None:
            raise NotFoundError("Transaction", transaction_id)
        return txn

    async def _ensure_account(self, user_id: str, account_id: str) -> None:
        account = await self.accounts.get_by_id(user_id, account_id)
        if account is None:
            raise NotFoundError("Account", account_id)

    async def create_transaction(self, user_id: str, data: TransactionCreate) -> Transaction:
        await self._ensure_account(user_id, data.account_id)
        txn = await self.repo.create(user_id, **data.model_dump())
        delta = transaction_balance_delta(txn)
        if delta:
            account = await self.accounts.get_by_id(user_id, data.account_id)
            assert account is not None
            await self.accounts.adjust_balance(account, delta)
        return txn

    async def update_transaction(
        self, user_id: str, transaction_id: str, data: TransactionUpdate
    ) -> Transaction:
        txn = await self.get_transaction(user_id, transaction_id)
        old_account_id = txn.account_id
        old_delta = transaction_balance_delta(txn)

        if data.account_id:
            await self._ensure_account(user_id, data.account_id)

        updated = await self.repo.update(txn, **data.model_dump(exclude_unset=True))

        # Reverse old balance impact, then apply new
        if old_delta:
            old_account = await self.accounts.get_by_id(user_id, old_account_id)
            if old_account:
                await self.accounts.adjust_balance(old_account, -old_delta)

        new_delta = transaction_balance_delta(updated)
        if new_delta:
            new_account = await self.accounts.get_by_id(user_id, updated.account_id)
            assert new_account is not None
            await self.accounts.adjust_balance(new_account, new_delta)

        return updated

    async def delete_transaction(self, user_id: str, transaction_id: str) -> None:
        txn = await self.get_transaction(user_id, transaction_id)
        delta = transaction_balance_delta(txn)
        if delta:
            account = await self.accounts.get_by_id(user_id, txn.account_id)
            if account:
                await self.accounts.adjust_balance(account, -delta)
        await self.repo.delete(txn)
