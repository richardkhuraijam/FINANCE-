"""Account data access — all queries scoped by user_id."""

from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.financial import Account


class AccountRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: str, account_id: str) -> Optional[Account]:
        result = await self.session.execute(
            select(Account).where(Account.id == account_id, Account.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        user_id: str,
        *,
        skip: int = 0,
        limit: int = 50,
        active_only: bool = False,
    ) -> tuple[list[Account], int]:
        base = select(Account).where(Account.user_id == user_id)
        if active_only:
            base = base.where(Account.is_active.is_(True))
        count_q = select(func.count()).select_from(base.subquery())
        total = (await self.session.execute(count_q)).scalar_one()
        result = await self.session.execute(
            base.order_by(Account.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all()), total

    async def create(self, user_id: str, **fields: object) -> Account:
        account = Account(user_id=user_id, **fields)
        self.session.add(account)
        await self.session.flush()
        await self.session.refresh(account)
        return account

    async def update(self, account: Account, **fields: object) -> Account:
        for key, value in fields.items():
            if value is not None:
                setattr(account, key, value)
        await self.session.flush()
        await self.session.refresh(account)
        return account

    async def delete(self, account: Account) -> None:
        await self.session.delete(account)
        await self.session.flush()

    async def adjust_balance(self, account: Account, delta: "Decimal") -> Account:
        from decimal import Decimal

        account.current_balance = Decimal(str(account.current_balance)) + delta
        await self.session.flush()
        await self.session.refresh(account)
        return account
