"""Balance delta helpers for transaction-driven account updates."""

from decimal import Decimal

from app.models.enums import TransactionType
from app.models.financial import Transaction


def transaction_balance_delta(txn: Transaction) -> Decimal:
    """
    Compute the signed balance change for a transaction.

    Income adds to balance; expenses subtract. Transfers are recorded but
    do not auto-adjust balance (dual-account transfers are a future enhancement).
    """
    amount = Decimal(str(txn.amount))
    if txn.transaction_type == TransactionType.INCOME:
        return amount
    if txn.transaction_type == TransactionType.EXPENSE:
        return -amount
    return Decimal("0")
