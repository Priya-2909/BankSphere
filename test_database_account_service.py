
from decimal import Decimal
from uuid import uuid4

import pytest

from dao.database_account_service import DatabaseAccountService
from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount
from util.db_connection import DBConnection


@pytest.fixture
def account_setup():
    connection = DBConnection.getConnection()
    cursor = connection.cursor()
    token = uuid4().hex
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
            ("Test", "Account", f"{token}@example.test", token[:10]),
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
        account_ids.append(account_id)
        connection.commit()

        yield {
            "service": DatabaseAccountService(),
            "customer_id": customer_id,
            "account_id": account_id,
        }
    finally:
        connection.rollback()
        if account_ids:
            cursor.execute(
                "DELETE FROM dbo.Card WHERE AccountID = ?",
                (account_ids[0],),
            )
            cursor.execute(
                """
                DELETE FROM dbo.FraudFlag
                WHERE TransactionID IN (
                    SELECT TransactionID FROM dbo.[Transaction]
                    WHERE AccountID = ?
                )
                """,
                (account_ids[0],),
            )
            cursor.execute(
                "DELETE FROM dbo.[Transaction] WHERE AccountID = ?",
                (account_ids[0],),
            )
            cursor.execute(
                "DELETE FROM dbo.Account WHERE AccountID = ?",
                (account_ids[0],),
            )
        if customer_id is not None:
            cursor.execute(
                "DELETE FROM dbo.Customer WHERE CustomerID = ?",
                (customer_id,),
            )
        connection.commit()
        cursor.close()
        DBConnection.closeConnection()


def test_get_account_by_id(account_setup):
    account = account_setup["service"].GetAccountById(
        account_setup["account_id"]
    )
    assert account is not None
    assert account.account_id == account_setup["account_id"]
    assert account.balance == 1000.0


def test_get_missing_account_returns_none(account_setup):
    assert account_setup["service"].GetAccountById(-999999) is None


def test_get_accounts_by_customer_id(account_setup):
    accounts = account_setup["service"].GetAccountsByCustomerId(
        account_setup["customer_id"]
    )
    assert any(a.account_id == account_setup["account_id"] for a in accounts)


def test_open_savings_account(account_setup):
    service = account_setup["service"]
    account = SavingsAccount(
        customer_id=account_setup["customer_id"],
        balance=250.0,
    )
    opened = service.OpenAccount(account)
    assert opened.account_id is not None
    try:
        assert service.GetAccountById(opened.account_id) is not None
    finally:
        connection = DBConnection.getConnection()
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM dbo.Account WHERE AccountID = ?",
            (opened.account_id,),
        )
        connection.commit()
        cursor.close()


def test_open_checking_account(account_setup):
    service = account_setup["service"]
    account = CheckingAccount(
        customer_id=account_setup["customer_id"],
        balance=500.0,
    )
    opened = service.OpenAccount(account)
    assert opened.account_id is not None
    try:
        assert service.GetAccountById(opened.account_id) is not None
    finally:
        connection = DBConnection.getConnection()
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM dbo.Account WHERE AccountID = ?",
            (opened.account_id,),
        )
        connection.commit()
        cursor.close()


def test_open_account_for_missing_customer_is_rejected(account_setup):
    account = SavingsAccount(customer_id=-999999, balance=100.0)
    with pytest.raises(ValueError, match="Customer does not exist"):
        account_setup["service"].OpenAccount(account)


def test_close_account(account_setup):
    service = account_setup["service"]
    assert service.CloseAccount(account_setup["account_id"]) is True
    account = service.GetAccountById(account_setup["account_id"])
    assert account.status == "Closed"


def test_update_account(account_setup):
    service = account_setup["service"]
    account = service.GetAccountById(account_setup["account_id"])
    account.balance = 1200.0
    account.status = "Active"

    updated = service.UpdateAccount(account)
    assert updated is not None

    refreshed = service.GetAccountById(account.account_id)
    assert refreshed.balance == 1200.0
