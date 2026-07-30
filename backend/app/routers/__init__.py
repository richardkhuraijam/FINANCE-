"""FastAPI route modules."""

from app.routers.accounts import router as accounts_router
from app.routers.auth import router as auth_router
from app.routers.budgets import router as budgets_router
from app.routers.goals import router as goals_router
from app.routers.health import router as health_router
from app.routers.reminders import router as reminders_router
from app.routers.transactions import router as transactions_router
from app.routers.users import router as users_router

__all__ = [
    "accounts_router",
    "auth_router",
    "budgets_router",
    "goals_router",
    "health_router",
    "reminders_router",
    "transactions_router",
    "users_router",
]
