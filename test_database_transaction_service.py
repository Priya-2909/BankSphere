
from datetime import datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from dao.database_transaction_service import DatabaseTransactionService
from exception.custom_exceptions import (
    AccountNotFoundError,
    AccountFrozenError,
    InsufficientBalanceError,
    InvalidTransactionAmountError,
)
from util.db_connection import DBConnection


@pytest.fixture
def bank_setup():
    """Create isolated SQL Server test data and always clean it up."""
    connection = DBConnection.getConnection()
    cursor = connection.cursor()

    token = uuid4().hex
    email = f"{token}@example.test"
    national_id = token[:10]

    customer_id = None
    account_ids = []

    try:
        cursor.execute(
            """
            INSERT INTO dbo.Customer
                (FirstName, LastName, Email, NationalID)
            OUTPUT INSERTED.CustomerID
            VALUES (?, ?, ?, ?)
            """,
            ("Sprint4", "TransactionTest", email, national_id),
        )
        customer_id = cursor.fetchone()[0]

        for account_type, balance, status in [
            ("Savings", Decimal("1000.00"), "Active"),
            ("Checking", Decimal("500.00"), "Active"),
            ("Savings", Decimal("100.00"), "Frozen"),
        ]:
            cursor.execute(
                """
                INSERT INTO dbo.Account
                    (CustomerID, AccountType, Balance, Status)
                OUTPUT INSERTED.AccountID
                VALUES (?, ?, ?, ?)
                """,
                (customer_id, account_type, balance, status),
            )
            account_ids.append(cursor.fetchone()[0])

        connection.commit()

        yield {
            "service": DatabaseTransactionService(),
            "customer_id": customer_id,
            "source_id": account_ids[0],
            "destination_id": account_ids[1],
            "frozen_id": account_ids[2],
        }

    finally:
        # Roll back any unfinished work before cleaning committed test data.
        connection.rollback()

        if account_ids:
            placeholders = ",".join("?" for _ in account_ids)
            cursor.execute(
                f"""
                DELETE FROM dbo.[Transaction]
                WHERE AccountID IN ({placeholders})
                   OR RelatedAccountID IN ({placeholders})
                """,
                tuple(account_ids) + tuple(account_ids),
            )

            cursor.execute(
                f"DELETE FROM dbo.Account WHERE AccountID IN ({placeholders})",
                tuple(account_ids),
            )

        if customer_id is not None:
            cursor.execute(
                "DELETE FROM dbo.Customer WHERE CustomerID = ?",
                (customer_id,),
            )

        connection.commit()
        cursor.close()
        DBConnection.closeConnection()


def get_balance(account_id):
    connection = DBConnection.getConnection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "SELECT Balance FROM dbo.Account WHERE AccountID = ?",
            (account_id,),
        )
        row = cursor.fetchone()
        return Decimal(str(row[0]))
    finally:
        cursor.close()


def test_database_deposit(bank_setup):
    source_id = bank_setup["source_id"]

    transaction = bank_setup["service"].Deposit(source_id, Decimal("50.00"))

    assert get_balance(source_id) == Decimal("1050.00")
    assert transaction.transaction_type == "Deposit"
    assert transaction.account_id == source_id


def test_database_withdraw(bank_setup):
    source_id = bank_setup["source_id"]

    transaction = bank_setup["service"].Withdraw(source_id, Decimal("100.00"))

    assert get_balance(source_id) == Decimal("900.00")
    assert transaction.transaction_type == "Withdrawal"


def test_database_transfer(bank_setup):
    source_id = bank_setup["source_id"]
    destination_id = bank_setup["destination_id"]

    transaction = bank_setup["service"].Transfer(
        source_id, destination_id, Decimal("200.00")
    )

    assert get_balance(source_id) == Decimal("800.00")
    assert get_balance(destination_id) == Decimal("700.00")
    assert transaction.transaction_type == "Transfer"
    assert transaction.related_account_id == destination_id


def test_database_insufficient_balance(bank_setup):
    source_id = bank_setup["source_id"]

    with pytest.raises(InsufficientBalanceError):
        bank_setup["service"].Withdraw(source_id, Decimal("5000.00"))

    assert get_balance(source_id) == Decimal("1000.00")


def test_database_negative_amount_rejected(bank_setup):
    with pytest.raises(InvalidTransactionAmountError):
        bank_setup["service"].Deposit(
            bank_setup["source_id"], Decimal("-10.00")
        )


def test_database_frozen_account_rejected(bank_setup):
    with pytest.raises(AccountFrozenError):
        bank_setup["service"].Deposit(
            bank_setup["frozen_id"], Decimal("10.00")
        )


def test_database_missing_account_rejected(bank_setup):
    with pytest.raises(AccountNotFoundError):
        bank_setup["service"].Deposit(999999999, Decimal("10.00"))


def test_database_statement(bank_setup):
    source_id = bank_setup["source_id"]
    service = bank_setup["service"]

    service.Deposit(source_id, Decimal("25.00"))

    now = datetime.now()
    statement = service.GetStatement(
        source_id,
        now - timedelta(minutes=5),
        now + timedelta(minutes=5),
    )

    assert any(
        item.account_id == source_id
        and item.transaction_type == "Deposit"
        and Decimal(str(item.amount)) == Decimal("25.00")
        for item in statement
    )
