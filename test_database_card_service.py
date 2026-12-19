
from datetime import date, timedelta
from uuid import uuid4

import pytest

from dao.database_card_service import DatabaseCardService
from exception.custom_exceptions import (
    AccountNotFoundError,
    CardExpiredError,
)
from util.db_connection import DBConnection


@pytest.fixture
def card_setup():
    """Create temporary SQL Server data and clean it up."""
    connection = DBConnection.getConnection()
    cursor = connection.cursor()

    token = uuid4().hex
    customer_id = None
    account_id = None
    card_ids = []

    try:
        cursor.execute(
            """
            INSERT INTO dbo.Customer
                (FirstName, LastName, Email, NationalID)
            OUTPUT INSERTED.CustomerID
            VALUES (?, ?, ?, ?)
            """,
            (
                "Sprint4",
                "CardTest",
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
            (customer_id, "Savings", 500.00, "Active"),
        )
        account_id = cursor.fetchone()[0]
        connection.commit()

        yield {
            "service": DatabaseCardService(),
            "account_id": account_id,
            "card_ids": card_ids,
        }

    finally:
        connection.rollback()

        if account_id is not None:
            cursor.execute(
                "SELECT CardID FROM dbo.Card WHERE AccountID = ?",
                (account_id,),
            )
            card_ids.extend(row[0] for row in cursor.fetchall())

            cursor.execute(
                "DELETE FROM dbo.Card WHERE AccountID = ?",
                (account_id,),
            )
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


def test_issue_and_retrieve_card(card_setup):
    service = card_setup["service"]
    account_id = card_setup["account_id"]

    card = service.IssueCard(account_id)

    assert card.card_id is not None
    assert card.account_id == account_id
    assert card.status == "Active"
    assert service.GetCardsByAccountId(account_id)[0].card_id == card.card_id


def test_block_card_persists_status(card_setup):
    service = card_setup["service"]
    card = service.IssueCard(card_setup["account_id"])

    blocked = service.BlockCard(card.card_id)
    retrieved = service.GetCardsByAccountId(card_setup["account_id"])

    assert blocked.status == "Blocked"
    assert any(
        item.card_id == card.card_id and item.status == "Blocked"
        for item in retrieved
    )
    assert service.Authorize(card.card_id, 10) is False


def test_authorize_active_card(card_setup):
    card = card_setup["service"].IssueCard(card_setup["account_id"])

    assert card_setup["service"].Authorize(card.card_id, 10) is True


def test_issue_card_for_missing_account(card_setup):
    with pytest.raises(AccountNotFoundError):
        card_setup["service"].IssueCard(-999999)


def test_authorize_missing_card(card_setup):
    with pytest.raises(ValueError, match="was not found"):
        card_setup["service"].Authorize(-999999, 10)


def test_authorize_nonpositive_amount(card_setup):
    with pytest.raises(ValueError, match="positive"):
        card_setup["service"].Authorize(-999999, 0)


def test_expired_card_rejected(card_setup):
    connection = DBConnection.getConnection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO dbo.Card
                (AccountID, CardNumberMasked, ExpiryDate, Status)
            OUTPUT INSERTED.CardID
            VALUES (?, ?, ?, ?)
            """,
            (
                card_setup["account_id"],
                "**** **** **** 9999",
                date.today() - timedelta(days=1),
                "Active",
            ),
        )
        card_id = cursor.fetchone()[0]
        connection.commit()

        with pytest.raises(CardExpiredError):
            card_setup["service"].Authorize(card_id, 10)
    finally:
        connection.rollback()
        cursor.close()
