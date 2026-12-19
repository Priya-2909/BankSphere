
from datetime import date, datetime
from decimal import Decimal

from dao.service_interfaces import IAccountService
from entity.account import Account
from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount
from util.db_connection import DBConnection


class DatabaseAccountService(IAccountService):
    """Account service backed by Microsoft SQL Server."""

    @staticmethod
    def _row_to_account(row):
        if row is None:
            return None

        account_id, customer_id, account_type, balance, opened_date, status = row

        if account_type == "Savings":
            account = SavingsAccount(
                account_id=account_id,
                customer_id=customer_id,
                balance=float(balance),
                opened_date=opened_date,
                status=status,
            )
        elif account_type == "Checking":
            account = CheckingAccount(
                account_id=account_id,
                customer_id=customer_id,
                balance=float(balance),
                opened_date=opened_date,
                status=status,
            )
        else:
            account = Account(
                account_id=account_id,
                customer_id=customer_id,
                account_type=account_type,
                balance=float(balance),
                opened_date=opened_date,
                status=status,
            )

        return account

    def GetAccountById(self, accountId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT AccountID, CustomerID, AccountType,
                       Balance, OpenedDate, Status
                FROM dbo.Account
                WHERE AccountID = ?
                """,
                (accountId,),
            )
            return self._row_to_account(cursor.fetchone())
        finally:
            cursor.close()

    def GetAccountsByCustomerId(self, customerId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT AccountID, CustomerID, AccountType,
                       Balance, OpenedDate, Status
                FROM dbo.Account
                WHERE CustomerID = ?
                ORDER BY AccountID
                """,
                (customerId,),
            )
            return [
                self._row_to_account(row)
                for row in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def OpenAccount(self, accountData):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "SELECT CustomerID FROM dbo.Customer WHERE CustomerID = ?",
                (accountData.customer_id,),
            )
            if cursor.fetchone() is None:
                raise ValueError("Customer does not exist.")

            cursor.execute(
                """
                INSERT INTO dbo.Account
                    (CustomerID, AccountType, Balance, OpenedDate, Status)
                OUTPUT INSERTED.AccountID
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    accountData.customer_id,
                    accountData.account_type,
                    Decimal(str(accountData.balance)),
                    accountData.opened_date or date.today(),
                    accountData.status,
                ),
            )

            accountData.account_id = cursor.fetchone()[0]
            conn.commit()
            return accountData

        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def UpdateAccount(self, accountData):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                UPDATE dbo.Account
                SET Balance = ?, Status = ?
                WHERE AccountID = ?
                """,
                (
                    Decimal(str(accountData.balance)),
                    accountData.status,
                    accountData.account_id,
                ),
            )
            updated = cursor.rowcount > 0
            conn.commit()

            return accountData if updated else None

        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def CloseAccount(self, accountId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                UPDATE dbo.Account
                SET Status = ?
                WHERE AccountID = ?
                """,
                ("Closed", accountId),
            )
            closed = cursor.rowcount > 0
            conn.commit()
            return closed

        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
