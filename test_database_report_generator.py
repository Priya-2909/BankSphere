
from datetime import datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from report.database_report_generator import DatabaseReportGenerator
from util.db_connection import DBConnection


@pytest.fixture
def report_setup():
    """Create isolated report data and clean it up afterward."""
    connection = DBConnection.getConnection()
    cursor = connection.cursor()

    token = uuid4().hex
    customer_id = None
    account_id = None
    transaction_ids = []
    flag_ids = []

    try:
        cursor.execute(
            """
            INSERT INTO dbo.Customer
                (FirstName, LastName, Email, NationalID)
            OUTPUT INSERTED.CustomerID
            VALUES (?, ?, ?, ?)
            """,
            (
                "Report",
                "Test",
                f"{token}@example.test",
                token[:10],
            ),
        )
        customer_id = cursor.fetchone()[0]

        cursor.execute(
            """
            INSERT INTO dbo.Account
                (CustomerID, AccountType, Balance, Status)
            OUTPUT INSERTED.AccountID
            VALUES (?, ?, ?, ?)
            """,
            (customer_id, "Savings", Decimal("1000.00"), "Active"),
        )
        account_id = cursor.fetchone()[0]

        now = datetime.now()
        transactions = [
            ("Deposit", Decimal("100.00"), now - timedelta(days=10)),
            ("Withdrawal", Decimal("25.00"), now - timedelta(days=5)),
            ("Transfer", Decimal("40.00"), now - timedelta(days=2)),
        ]

        for transaction_type, amount, transaction_date in transactions:
            cursor.execute(
                """
                INSERT INTO dbo.[Transaction]
                    (AccountID, TransactionType, Amount, TransactionDate)
                OUTPUT INSERTED.TransactionID
                VALUES (?, ?, ?, ?)
                """,
                (account_id, transaction_type, amount, transaction_date),
            )
            transaction_ids.append(cursor.fetchone()[0])

        cursor.execute(
            """
            INSERT INTO dbo.FraudFlag
                (TransactionID, Reason, FlaggedOn, Reviewed)
            OUTPUT INSERTED.FlagID
            VALUES (?, ?, SYSDATETIME(), 0)
            """,
            (transaction_ids[1], f"Report test {token}"),
        )
        flag_ids.append(cursor.fetchone()[0])

        connection.commit()

        yield {
            "account_id": account_id,
            "transaction_ids": transaction_ids,
            "flag_ids": flag_ids,
            "now": now,
            "generator": DatabaseReportGenerator(),
        }

    finally:
        connection.rollback()

        if flag_ids:
            placeholders = ",".join("?" for _ in flag_ids)
            cursor.execute(
                f"DELETE FROM dbo.FraudFlag WHERE FlagID IN ({placeholders})",
                tuple(flag_ids),
            )

        if transaction_ids:
            placeholders = ",".join("?" for _ in transaction_ids)
            cursor.execute(
                f"""
                DELETE FROM dbo.[Transaction]
                WHERE TransactionID IN ({placeholders})
                """,
                tuple(transaction_ids),
            )

        if account_id is not None:
            cursor.execute(
                "DELETE FROM dbo.Account WHERE AccountID = ?",
                (account_id,),
            )

        if customer_id is not None:
            cursor.execute(
                "DELETE FROM dbo.Customer WHERE CustomerID = ?",
                (customer_id,),
            )

        connection.commit()
        cursor.close()
        DBConnection.closeConnection()


def test_database_account_statement(report_setup):
    data = report_setup
    statement = data["generator"].get_account_statement(
        data["account_id"],
        data["now"] - timedelta(days=15),
        data["now"],
    )

    returned_ids = {row["transaction_id"] for row in statement}
    assert set(data["transaction_ids"]).issubset(returned_ids)


def test_database_account_statement_invalid_range(report_setup):
    data = report_setup

    with pytest.raises(ValueError):
        data["generator"].get_account_statement(
            data["account_id"],
            data["now"],
            data["now"] - timedelta(days=1),
        )


def test_database_account_statement_missing_account(report_setup):
    data = report_setup

    with pytest.raises(ValueError):
        data["generator"].get_account_statement(
            -999999, data["now"], data["now"]
        )


def test_database_monthly_transaction_volume(report_setup):
    data = report_setup
    volume = data["generator"].get_monthly_transaction_volume()
    month = data["now"].strftime("%Y-%m")

    assert month in volume
    assert volume[month] >= 3


def test_database_top_spending_customers(report_setup):
    data = report_setup
    results = data["generator"].get_top_spending_customers(limit=100)
    
    assert any(
        row["customer_id"] is not None
        and row["first_name"] == "Report"
        and row["last_name"] == "Test"
        and Decimal(str(row["total_spending"])) == Decimal("65.00")
        for row in results
    )


def test_database_top_spending_rejects_invalid_limit(report_setup):
    generator = report_setup["generator"]

    with pytest.raises(ValueError):
        generator.get_top_spending_customers(limit=-1)


def test_database_unreviewed_fraud_flags(report_setup):
    data = report_setup
    results = data["generator"].get_unreviewed_fraud_flags()

    assert any(
        row["flag_id"] == data["flag_ids"][0]
        and row["reviewed"] in (False, 0)
        for row in results
    )
