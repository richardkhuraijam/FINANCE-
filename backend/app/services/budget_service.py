"""Budget CRUD and spending summary against transactions."""

from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.financial import Budget
from app.repositories.budget_repository import BudgetRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.financial import BudgetCreate, BudgetSummaryResponse, BudgetUpdate


class BudgetService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = BudgetRepository(session)
        self.transactions = TransactionRepository(session)

    async def list_budgets(
        self, user_id: str, *, page: int = 1, page_size: int = 50, active_only: bool = False
    ) -> tuple[list[Budget], int]:
        skip = (page - 1) * page_size
        return await self.repo.list_for_user(user_id, skip=skip, limit=page_size, active_only=active_only)

    async def get_budget(self, user_id: str, budget_id: str) -> Budget:
        budget = await self.repo.get_by_id(user_id, budget_id)
        if budget is None:
            raise NotFoundError("Budget", budget_id)
        return budget

    async def create_budget(self, user_id: str, data: BudgetCreate) -> Budget:
        return await self.repo.create(user_id, **data.model_dump())

    async def update_budget(self, user_id: str, budget_id: str, data: BudgetUpdate) -> Budget:
        budget = await self.get_budget(user_id, budget_id)
        return await self.repo.update(budget, **data.model_dump(exclude_unset=True))

    async def delete_budget(self, user_id: str, budget_id: str) -> None:
        budget = await self.get_budget(user_id, budget_id)
        await self.repo.delete(budget)

    async def get_summary(self, user_id: str, budget_id: str) -> BudgetSummaryResponse:
        """Calculate spent vs limit by summing expense transactions in the budget period."""
        budget = await self.get_budget(user_id, budget_id)
        period_end = budget.end_date or date.today()
        spent = await self.transactions.sum_expenses_by_category(
            user_id, budget.category, budget.start_date, period_end
        )
        remaining = budget.amount_limit - spent
        percent = float(spent / budget.amount_limit * 100) if budget.amount_limit else 0.0
        return BudgetSummaryResponse(
            budget_id=budget.id,
            category=budget.category,
            amount_limit=budget.amount_limit,
            spent=spent,
            remaining=remaining,
            percent_used=round(percent, 2),
            period_start=budget.start_date,
            period_end=budget.end_date,
        )
