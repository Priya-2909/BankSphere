
from datetime import datetime
from decimal import Decimal

from dao.service_interfaces import ITransactionService
from entity.transaction import Transaction
from exception.custom_exceptions import (
    AccountNotFoundError,
    AccountFrozenError,
    InsufficientBalanceError,
    InvalidTransactionAmountError,
)
from util.db_connection import DBConnection


class DatabaseTransactionService(ITransactionService):
    """Process deposits, withdrawals, transfers, and statements in SQL Server."""

    def _get_account(self, cursor, account_id):
        cursor.execute(
            """
            SELECT AccountID, Balance, Status
            FROM dbo.Account WITH (UPDLOCK, HOLDLOCK)
            WHERE AccountID = ?
            """,
            (account_id,),
        )
        row = cursor.fetchone()

        if row is None:
            raise AccountNotFoundError(
                f"Account {account_id} was not found."
            )

        if row[2] in ("Frozen", "Closed"):
            raise AccountFrozenError(
                f"Account {account_id} is {row[2]}."
            )

        return row

    @staticmethod
    def _validate_amount(amount):
        if amount <= 0:
            raise InvalidTransactionAmountError(
                "Transaction amount must be positive."
            )
        return Decimal(str(amount))

    @staticmethod
    def _insert_transaction(
        cursor, account_id, transaction_type, amount,
        related_account_id=None
    ):
        cursor.execute(
            """
            INSERT INTO dbo.[Transaction]
                (AccountID, TransactionType, Amount,
                 TransactionDate, RelatedAccountID)
            OUTPUT INSERTED.TransactionID, INSERTED.TransactionDate
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                account_id,
                transaction_type,
                amount,
                datetime.now(),
                related_account_id,
            ),
        )
        return cursor.fetchone()

    def _run_balance_operation(self, account_id, amount, operation):
        amount = self._validate_amount(amount)
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            account = self._get_account(cursor, account_id)
            balance = Decimal(str(account[1]))

            if operation == "Deposit":
                new_balance = balance + amount
            else:
                if balance < amount:
                    raise InsufficientBalanceError(
                        "Insufficient account balance."
                    )
                new_balance = balance - amount

            cursor.execute(
                """
                UPDATE dbo.Account
                SET Balance = ?
                WHERE AccountID = ?
                """,
                (new_balance, account_id),
            )

            row = self._insert_transaction(
                cursor, account_id, operation, amount
            )
            conn.commit()

            transaction_id, transaction_date = row
            return Transaction(
                transaction_id=transaction_id,
                account_id=account_id,
                transaction_type=operation,
                amount=float(amount),
                transaction_date=transaction_date,
            )

        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def Deposit(self, accountId, amount):
        return self._run_balance_operation(
            accountId, amount, "Deposit"
        )

    def Withdraw(self, accountId, amount):
        return self._run_balance_operation(
            accountId, amount, "Withdrawal"
        )

    def Transfer(self, fromAccountId, toAccountId, amount):
        amount = self._validate_amount(amount)

        if fromAccountId == toAccountId:
            raise ValueError(
                "Source and destination accounts must differ."
            )

        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            # Lock accounts in consistent order to reduce deadlock risk.
            account_ids = sorted([fromAccountId, toAccountId])
            rows = {}

            for account_id in account_ids:
                rows[account_id] = self._get_account(
                    cursor, account_id
                )

            source_balance = Decimal(
                str(rows[fromAccountId][1])
            )
            destination_balance = Decimal(
                str(rows[toAccountId][1])
            )

            if source_balance < amount:
                raise InsufficientBalanceError(
                    "Insufficient account balance for transfer."
                )

            cursor.execute(
                """
                UPDATE dbo.Account
                SET Balance = ?
                WHERE AccountID = ?
                """,
                (source_balance - amount, fromAccountId),
            )

            cursor.execute(
                """
                UPDATE dbo.Account
                SET Balance = ?
                WHERE AccountID = ?
                """,
                (destination_balance + amount, toAccountId),
            )

            row = self._insert_transaction(
                cursor,
                fromAccountId,
                "Transfer",
                amount,
                toAccountId,
            )

            conn.commit()

            transaction_id, transaction_date = row
            return Transaction(
                transaction_id=transaction_id,
                account_id=fromAccountId,
                transaction_type="Transfer",
                amount=float(amount),
                transaction_date=transaction_date,
                related_account_id=toAccountId,
            )

        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def GetStatement(self, accountId, fromDate, toDate):
        if fromDate > toDate:
            raise ValueError(
                "fromDate cannot be later than toDate."
            )

        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT AccountID
                FROM dbo.Account
                WHERE AccountID = ?
                """,
                (accountId,),
            )
            if cursor.fetchone() is None:
                raise AccountNotFoundError(
                    f"Account {accountId} was not found."
                )

            cursor.execute(
                """
                SELECT TransactionID, AccountID, TransactionType,
                       Amount, TransactionDate, RelatedAccountID
                FROM dbo.[Transaction]
                WHERE (AccountID = ? OR RelatedAccountID = ?)
                  AND TransactionDate >= ?
                  AND TransactionDate <= ?
                ORDER BY TransactionDate, TransactionID
                """,
                (accountId, accountId, fromDate, toDate),
            )

            return [
                Transaction(
                    transaction_id=row[0],
                    account_id=row[1],
                    transaction_type=row[2],
                    amount=float(row[3]),
                    transaction_date=row[4],
                    related_account_id=row[5],
                )
                for row in cursor.fetchall()
            ]
        finally:
            cursor.close()
