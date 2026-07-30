"""Account CRUD service — user-scoped."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.financial import Account
from app.repositories.account_repository import AccountRepository
from app.schemas.financial import AccountCreate, AccountUpdate


class AccountService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = AccountRepository(session)

    async def list_accounts(
        self, user_id: str, *, page: int = 1, page_size: int = 50, active_only: bool = False
    ) -> tuple[list[Account], int]:
        skip = (page - 1) * page_size
        return await self.repo.list_for_user(user_id, skip=skip, limit=page_size, active_only=active_only)

    async def get_account(self, user_id: str, account_id: str) -> Account:
        account = await self.repo.get_by_id(user_id, account_id)
        if account is None:
            raise NotFoundError("Account", account_id)
        return account

    async def create_account(self, user_id: str, data: AccountCreate) -> Account:
        return await self.repo.create(user_id, **data.model_dump())

    async def update_account(self, user_id: str, account_id: str, data: AccountUpdate) -> Account:
        account = await self.get_account(user_id, account_id)
        return await self.repo.update(account, **data.model_dump(exclude_unset=True))

    async def delete_account(self, user_id: str, account_id: str) -> None:
        account = await self.get_account(user_id, account_id)
        await self.repo.delete(account)
