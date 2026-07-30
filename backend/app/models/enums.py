"""Shared enumerations used across ORM models and Pydantic schemas."""

import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    STAFF = "staff"
    MANAGER = "manager"
    CUSTOMER = "customer"


class AccountType(str, enum.Enum):
    CHECKING = "checking"
    SAVINGS = "savings"
    CREDIT = "credit"
    INVESTMENT = "investment"
    LOAN = "loan"
    OTHER = "other"


class TransactionType(str, enum.Enum):
    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"


class BudgetPeriod(str, enum.Enum):
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"


class GoalType(str, enum.Enum):
    SAVINGS = "savings"
    DEBT_PAYOFF = "debt_payoff"
    EMERGENCY_FUND = "emergency_fund"
    INVESTMENT = "investment"


class DocumentType(str, enum.Enum):
    STATEMENT = "statement"
    BILL = "bill"
    BUDGET = "budget"
    POLICY = "policy"
    TAX_NOTE = "tax_note"
    INVESTMENT_NOTE = "investment_note"
    OTHER = "other"


class DocumentStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"


class MessageRole(str, enum.Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ReminderStatus(str, enum.Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    DISMISSED = "dismissed"
