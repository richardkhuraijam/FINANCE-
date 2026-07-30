"""Core CRUD tests for accounts, transactions, budgets, goals, reminders."""

from datetime import date, datetime, timezone

import pytest
from httpx import AsyncClient

REGISTER_B = {
    "email": "other@example.com",
    "password": "SecurePass1",
    "full_name": "Other User",
    "consent_data_processing": True,
    "consent_ai_analysis": True,
}


def auth(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


@pytest.mark.asyncio
async def test_accounts_crud(client: AsyncClient, registered_user: dict) -> None:
    headers = auth(registered_user["tokens"]["access_token"])

    create = await client.post(
        "/api/v1/accounts",
        headers=headers,
        json={
            "name": "Checking",
            "account_type": "checking",
            "institution": "Test Bank",
            "currency": "USD",
            "current_balance": "1000.00",
        },
    )
    assert create.status_code == 201
    account_id = create.json()["id"]
    assert create.json()["current_balance"] == "1000.00"

    get_one = await client.get(f"/api/v1/accounts/{account_id}", headers=headers)
    assert get_one.status_code == 200

    update = await client.patch(
        f"/api/v1/accounts/{account_id}",
        headers=headers,
        json={"name": "Primary Checking"},
    )
    assert update.status_code == 200
    assert update.json()["name"] == "Primary Checking"

    listing = await client.get("/api/v1/accounts", headers=headers)
    assert listing.status_code == 200
    assert listing.json()["total"] >= 1

    delete = await client.delete(f"/api/v1/accounts/{account_id}", headers=headers)
    assert delete.status_code == 200


@pytest.mark.asyncio
async def test_transactions_update_account_balance(
    client: AsyncClient, registered_user: dict
) -> None:
    headers = auth(registered_user["tokens"]["access_token"])

    account = await client.post(
        "/api/v1/accounts",
        headers=headers,
        json={"name": "Wallet", "account_type": "checking", "current_balance": "500.00"},
    )
    account_id = account.json()["id"]

    expense = await client.post(
        "/api/v1/transactions",
        headers=headers,
        json={
            "account_id": account_id,
            "transaction_type": "expense",
            "amount": "50.00",
            "category": "groceries",
            "transaction_date": str(date.today()),
        },
    )
    assert expense.status_code == 201

    acct = await client.get(f"/api/v1/accounts/{account_id}", headers=headers)
    assert acct.json()["current_balance"] == "450.00"

    income = await client.post(
        "/api/v1/transactions",
        headers=headers,
        json={
            "account_id": account_id,
            "transaction_type": "income",
            "amount": "100.00",
            "category": "salary",
            "transaction_date": str(date.today()),
        },
    )
    assert income.status_code == 201
    acct = await client.get(f"/api/v1/accounts/{account_id}", headers=headers)
    assert acct.json()["current_balance"] == "550.00"


@pytest.mark.asyncio
async def test_budget_summary(client: AsyncClient, registered_user: dict) -> None:
    headers = auth(registered_user["tokens"]["access_token"])

    account = await client.post(
        "/api/v1/accounts",
        headers=headers,
        json={"name": "Checking", "account_type": "checking"},
    )
    account_id = account.json()["id"]

    await client.post(
        "/api/v1/transactions",
        headers=headers,
        json={
            "account_id": account_id,
            "transaction_type": "expense",
            "amount": "75.00",
            "category": "dining",
            "transaction_date": str(date.today()),
        },
    )

    budget = await client.post(
        "/api/v1/budgets",
        headers=headers,
        json={
            "name": "Dining Out",
            "category": "dining",
            "amount_limit": "200.00",
            "period": "monthly",
            "start_date": str(date.today().replace(day=1)),
        },
    )
    assert budget.status_code == 201
    budget_id = budget.json()["id"]

    summary = await client.get(f"/api/v1/budgets/{budget_id}/summary", headers=headers)
    assert summary.status_code == 200
    data = summary.json()
    assert data["spent"] == "75.00"
    assert data["remaining"] == "125.00"


@pytest.mark.asyncio
async def test_goals_crud(client: AsyncClient, registered_user: dict) -> None:
    headers = auth(registered_user["tokens"]["access_token"])

    create = await client.post(
        "/api/v1/goals",
        headers=headers,
        json={
            "name": "Vacation Fund",
            "goal_type": "savings",
            "target_amount": "3000.00",
            "current_amount": "500.00",
        },
    )
    assert create.status_code == 201
    assert create.json()["progress_percent"] == pytest.approx(16.67, rel=0.01)
    goal_id = create.json()["id"]

    update = await client.patch(
        f"/api/v1/goals/{goal_id}",
        headers=headers,
        json={"current_amount": "3000.00"},
    )
    assert update.status_code == 200
    assert update.json()["is_completed"] is True
    assert update.json()["progress_percent"] == 100.0


@pytest.mark.asyncio
async def test_reminders_crud(client: AsyncClient, registered_user: dict) -> None:
    headers = auth(registered_user["tokens"]["access_token"])
    due = datetime(2026, 8, 15, 12, 0, tzinfo=timezone.utc).isoformat()

    create = await client.post(
        "/api/v1/reminders",
        headers=headers,
        json={
            "title": "Rent",
            "due_date": due,
            "amount": "1200.00",
            "category": "housing",
        },
    )
    assert create.status_code == 201
    reminder_id = create.json()["id"]

    complete = await client.patch(
        f"/api/v1/reminders/{reminder_id}",
        headers=headers,
        json={"status": "completed"},
    )
    assert complete.status_code == 200
    assert complete.json()["status"] == "completed"


@pytest.mark.asyncio
async def test_user_cannot_access_other_users_data(client: AsyncClient, registered_user: dict) -> None:
    """Ensure resources are isolated per user."""
    headers_a = auth(registered_user["tokens"]["access_token"])

    account = await client.post(
        "/api/v1/accounts",
        headers=headers_a,
        json={"name": "Secret", "account_type": "savings"},
    )
    account_id = account.json()["id"]

    reg_b = await client.post("/api/v1/auth/register", json=REGISTER_B)
    headers_b = auth(reg_b.json()["access_token"])

    forbidden = await client.get(f"/api/v1/accounts/{account_id}", headers=headers_b)
    assert forbidden.status_code == 404


@pytest.mark.asyncio
async def test_financial_routes_require_auth(client: AsyncClient) -> None:
    response = await client.get("/api/v1/accounts")
    assert response.status_code == 401
