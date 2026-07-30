"""Pydantic schemas for accounts, transactions, budgets, goals, reminders."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from app.models.enums import (
    AccountType,
    BudgetPeriod,
    GoalType,
    ReminderStatus,
    TransactionType,
)
from app.schemas.common import ORMBase, TimestampSchema


def _currency_upper(value: str) -> str:
    v = value.strip().upper()
    if len(v) != 3 or not v.isalpha():
        raise ValueError("Currency must be a 3-letter ISO code")
    return v


def _positive_decimal(value: Decimal) -> Decimal:
    if value <= 0:
        raise ValueError("Amount must be greater than zero")
    return value


# --- Accounts ---


class AccountCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, examples=["Primary Checking"])
    account_type: AccountType = Field(..., examples=[AccountType.CHECKING])
    institution: Optional[str] = Field(None, max_length=255, examples=["Chase"])
    currency: str = Field(default="USD", examples=["USD"])
    current_balance: Decimal = Field(default=Decimal("0.00"), examples=["1500.00"])
    notes: Optional[str] = None

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        return _currency_upper(value)


class AccountUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    account_type: Optional[AccountType] = None
    institution: Optional[str] = Field(None, max_length=255)
    currency: Optional[str] = None
    current_balance: Optional[Decimal] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        return _currency_upper(value)


class AccountResponse(ORMBase, TimestampSchema):
    id: str
    user_id: str
    name: str
    account_type: AccountType
    institution: Optional[str] = None
    currency: str
    current_balance: Decimal
    is_active: bool
    notes: Optional[str] = None


# --- Transactions ---


class TransactionCreate(BaseModel):
    account_id: str
    transaction_type: TransactionType
    amount: Decimal = Field(..., examples=["42.50"])
    currency: str = Field(default="USD")
    category: Optional[str] = Field(None, max_length=100, examples=["groceries"])
    description: Optional[str] = Field(None, max_length=500)
    transaction_date: date
    merchant: Optional[str] = Field(None, max_length=255)

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: Decimal) -> Decimal:
        return _positive_decimal(value)

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        return _currency_upper(value)


class TransactionUpdate(BaseModel):
    account_id: Optional[str] = None
    transaction_type: Optional[TransactionType] = None
    amount: Optional[Decimal] = None
    currency: Optional[str] = None
    category: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    transaction_date: Optional[date] = None
    merchant: Optional[str] = Field(None, max_length=255)

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: Optional[Decimal]) -> Optional[Decimal]:
        if value is None:
            return value
        return _positive_decimal(value)

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        return _currency_upper(value)


class TransactionResponse(ORMBase, TimestampSchema):
    id: str
    user_id: str
    account_id: str
    transaction_type: TransactionType
    amount: Decimal
    currency: str
    category: Optional[str] = None
    description: Optional[str] = None
    transaction_date: date
    merchant: Optional[str] = None


# --- Budgets ---


class BudgetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, examples=["Groceries"])
    category: str = Field(..., min_length=1, max_length=100, examples=["groceries"])
    amount_limit: Decimal = Field(..., examples=["500.00"])
    period: BudgetPeriod = Field(default=BudgetPeriod.MONTHLY)
    currency: str = Field(default="USD")
    start_date: date
    end_date: Optional[date] = None
    is_active: bool = True

    @field_validator("amount_limit")
    @classmethod
    def validate_limit(cls, value: Decimal) -> Decimal:
        return _positive_decimal(value)

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        return _currency_upper(value)


class BudgetUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    amount_limit: Optional[Decimal] = None
    period: Optional[BudgetPeriod] = None
    currency: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: Optional[bool] = None

    @field_validator("amount_limit")
    @classmethod
    def validate_limit(cls, value: Optional[Decimal]) -> Optional[Decimal]:
        if value is None:
            return value
        return _positive_decimal(value)

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        return _currency_upper(value)


class BudgetResponse(ORMBase, TimestampSchema):
    id: str
    user_id: str
    name: str
    category: str
    amount_limit: Decimal
    period: BudgetPeriod
    currency: str
    start_date: date
    end_date: Optional[date] = None
    is_active: bool


class BudgetSummaryResponse(BaseModel):
    budget_id: str
    category: str
    amount_limit: Decimal
    spent: Decimal
    remaining: Decimal
    percent_used: float
    period_start: date
    period_end: Optional[date] = None


# --- Goals ---


class GoalCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, examples=["Emergency Fund"])
    goal_type: GoalType
    target_amount: Decimal = Field(..., examples=["10000.00"])
    current_amount: Decimal = Field(default=Decimal("0.00"), examples=["2500.00"])
    currency: str = Field(default="USD")
    target_date: Optional[date] = None
    description: Optional[str] = None

    @field_validator("target_amount")
    @classmethod
    def validate_target(cls, value: Decimal) -> Decimal:
        return _positive_decimal(value)

    @field_validator("current_amount")
    @classmethod
    def validate_current(cls, value: Decimal) -> Decimal:
        if value < 0:
            raise ValueError("Current amount cannot be negative")
        return value

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        return _currency_upper(value)


class GoalUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    goal_type: Optional[GoalType] = None
    target_amount: Optional[Decimal] = None
    current_amount: Optional[Decimal] = None
    currency: Optional[str] = None
    target_date: Optional[date] = None
    description: Optional[str] = None
    is_completed: Optional[bool] = None

    @field_validator("target_amount")
    @classmethod
    def validate_target(cls, value: Optional[Decimal]) -> Optional[Decimal]:
        if value is None:
            return value
        return _positive_decimal(value)

    @field_validator("current_amount")
    @classmethod
    def validate_current(cls, value: Optional[Decimal]) -> Optional[Decimal]:
        if value is not None and value < 0:
            raise ValueError("Current amount cannot be negative")
        return value

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        return _currency_upper(value)


class GoalResponse(ORMBase, TimestampSchema):
    id: str
    user_id: str
    name: str
    goal_type: GoalType
    target_amount: Decimal
    current_amount: Decimal
    currency: str
    target_date: Optional[date] = None
    description: Optional[str] = None
    is_completed: bool
    progress_percent: float = Field(default=0.0, description="Percentage toward target (0–100+)")


# --- Reminders ---


class ReminderCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, examples=["Electric bill"])
    description: Optional[str] = None
    due_date: datetime
    amount: Optional[Decimal] = Field(None, examples=["120.00"])
    category: Optional[str] = Field(None, max_length=100, examples=["utilities"])
    status: ReminderStatus = Field(default=ReminderStatus.ACTIVE)

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: Optional[Decimal]) -> Optional[Decimal]:
        if value is None:
            return value
        return _positive_decimal(value)


class ReminderUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    amount: Optional[Decimal] = None
    category: Optional[str] = Field(None, max_length=100)
    status: Optional[ReminderStatus] = None

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: Optional[Decimal]) -> Optional[Decimal]:
        if value is None:
            return value
        return _positive_decimal(value)


class ReminderResponse(ORMBase, TimestampSchema):
    id: str
    user_id: str
    title: str
    description: Optional[str] = None
    due_date: datetime
    amount: Optional[Decimal] = None
    status: ReminderStatus
    category: Optional[str] = None
