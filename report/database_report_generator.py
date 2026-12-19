
from datetime import date, datetime
from decimal import Decimal

from util.db_connection import DBConnection


class DatabaseReportGenerator:
    """Generate banking reports from SQL Server data."""

    def get_account_statement(self, account_id, from_date, to_date):
        """Return an account's transactions within an inclusive date range."""
        if from_date > to_date:
            raise ValueError("from_date cannot be later than to_date.")

        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT AccountID
                FROM dbo.Account
                WHERE AccountID = ?
                """,
                (account_id,),
            )
            if cursor.fetchone() is None:
                raise ValueError(f"Account {account_id} was not found.")

            cursor.execute(
                """
                SELECT TransactionID, AccountID, TransactionType,
                       Amount, TransactionDate, RelatedAccountID
                FROM dbo.[Transaction]
                WHERE (AccountID = ? OR RelatedAccountID = ?)
                  AND TransactionDate >= ?
                  AND TransactionDate < DATEADD(DAY, 1, ?)
                ORDER BY TransactionDate, TransactionID
                """,
                (account_id, account_id, from_date, to_date),
            )

            return [
                {
                    "transaction_id": row[0],
                    "account_id": row[1],
                    "transaction_type": row[2],
                    "amount": row[3],
                    "transaction_date": row[4],
                    "related_account_id": row[5],
                }
                for row in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def get_monthly_transaction_volume(self):
        """Count transactions grouped by calendar month."""
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT
                    YEAR(TransactionDate) AS TransactionYear,
                    MONTH(TransactionDate) AS TransactionMonth,
                    COUNT(*) AS TransactionCount
                FROM dbo.[Transaction]
                WHERE TransactionDate IS NOT NULL
                GROUP BY YEAR(TransactionDate), MONTH(TransactionDate)
                ORDER BY TransactionYear, TransactionMonth
                """
            )

            return {
                f"{row[0]:04d}-{row[1]:02d}": row[2]
                for row in cursor.fetchall()
            }
        finally:
            cursor.close()

    def get_top_spending_customers(self, limit=5):
        """Rank customers by withdrawal and transfer amounts."""
        if not isinstance(limit, int) or isinstance(limit, bool) or limit < 0:
            raise ValueError("limit must be a non-negative integer.")

        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT TOP (?)
                    c.CustomerID,
                    c.FirstName,
                    c.LastName,
                    SUM(t.Amount) AS TotalSpending
                FROM dbo.Customer AS c
                INNER JOIN dbo.Account AS a
                    ON a.CustomerID = c.CustomerID
                INNER JOIN dbo.[Transaction] AS t
                    ON t.AccountID = a.AccountID
                WHERE LOWER(t.TransactionType)
                    IN ('withdrawal', 'withdraw', 'transfer', 'debit')
                GROUP BY c.CustomerID, c.FirstName, c.LastName
                ORDER BY SUM(t.Amount) DESC, c.CustomerID
                """,
                (limit,),
            )

            return [
                {
                    "customer_id": row[0],
                    "first_name": row[1],
                    "last_name": row[2],
                    "total_spending": row[3],
                }
                for row in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def get_unreviewed_fraud_flags(self):
        """Return fraud flags that have not been reviewed."""
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT FlagID, TransactionID, Reason, FlaggedOn, Reviewed
                FROM dbo.FraudFlag
                WHERE Reviewed = 0
                ORDER BY FlaggedOn, FlagID
                """
            )

            return [
                {
                    "flag_id": row[0],
                    "transaction_id": row[1],
                    "reason": row[2],
                    "flagged_on": row[3],
                    "reviewed": row[4],
                }
                for row in cursor.fetchall()
            ]
        finally:
            cursor.close()
