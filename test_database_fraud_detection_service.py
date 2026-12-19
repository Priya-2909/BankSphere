
from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from dao.database_fraud_detection_service import (
    DatabaseFraudDetectionService,
)
from exception.custom_exceptions import SuspiciousActivityError
from util.db_connection import DBConnection


@pytest.fixture
def fraud_setup():
    """Create isolated test records and clean them up afterward."""
    conn = DBConnection.getConnection()
    cursor = conn.cursor()

    token = uuid4().hex
    customer_id = None
    account_id = None

    try:
        cursor.execute(
            """
            INSERT INTO dbo.Customer
                (FirstName, LastName, Email, NationalID)
            OUTPUT INSERTED.CustomerID
            VALUES (?, ?, ?, ?)
            """,
            (
                "FraudTest",
                "Customer",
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
            (customer_id, "Savings", 1000.00, "Active"),
        )
        account_id = cursor.fetchone()[0]
        conn.commit()

        yield {
            "service": DatabaseFraudDetectionService(),
            "account_id": account_id,
        }

    finally:
        conn.rollback()

        if account_id is not None:
            cursor.execute(
                """
                DELETE FROM dbo.FraudFlag
                WHERE TransactionID IN (
                    SELECT TransactionID
                    FROM dbo.[Transaction]
                    WHERE AccountID = ?
                )
                """,
                (account_id,),
            )
            cursor.execute(
                """
                DELETE FROM dbo.[Transaction]
                WHERE AccountID = ?
                """,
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

        conn.commit()
        cursor.close()
        DBConnection.closeConnection()


def insert_transfers(account_id, count, start_time=None):
    """Insert test transfers within a controlled time window."""
    conn = DBConnection.getConnection()
    cursor = conn.cursor()

    if start_time is None:
        start_time = datetime.now()

    transaction_ids = []

    try:
        for index in range(count):
            transaction_time = start_time + timedelta(
                seconds=index * 10
            )

            cursor.execute(
                """
                INSERT INTO dbo.[Transaction]
                    (AccountID, TransactionType, Amount,
                     TransactionDate, RelatedAccountID)
                OUTPUT INSERTED.TransactionID
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    account_id,
                    "Transfer",
                    10.00,
                    transaction_time,
                    None,
                ),
            )
            transaction_ids.append(cursor.fetchone()[0])

        conn.commit()
        return transaction_ids

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()


def test_evaluate_nonexistent_transaction(fraud_setup):
    result = fraud_setup["service"].Evaluate(-999999)

    assert result is None


def test_evaluate_fewer_than_five_transfers(fraud_setup):
    transaction_ids = insert_transfers(
        fraud_setup["account_id"], 4
    )

    result = fraud_setup["service"].Evaluate(transaction_ids[0])

    assert result is None

    flags = fraud_setup["service"].GetUnreviewedFlags()

    assert not any(
        flag.transaction_id in transaction_ids
        for flag in flags
    )


def test_detect_rapid_transfers_and_create_flag(fraud_setup):
    transaction_ids = insert_transfers(
        fraud_setup["account_id"], 5
    )

    with pytest.raises(
        SuspiciousActivityError,
        match="five or more rapid transfers",
    ):
        fraud_setup["service"].Evaluate(transaction_ids[0])

    flags = fraud_setup["service"].GetUnreviewedFlags()

    assert any(
        flag.transaction_id == transaction_ids[0]
        and not flag.reviewed
        for flag in flags
    )


def test_review_flag(fraud_setup):
    transaction_ids = insert_transfers(
        fraud_setup["account_id"], 5
    )

    with pytest.raises(SuspiciousActivityError):
        fraud_setup["service"].Evaluate(transaction_ids[0])

    flags = fraud_setup["service"].GetUnreviewedFlags()

    flag = next(
        item
        for item in flags
        if item.transaction_id == transaction_ids[0]
    )

    reviewed = fraud_setup["service"].ReviewFlag(flag.flag_id)

    assert reviewed.reviewed is True

    remaining_flags = (
        fraud_setup["service"].GetUnreviewedFlags()
    )

    assert all(
        item.flag_id != flag.flag_id
        for item in remaining_flags
    )


def test_review_missing_flag(fraud_setup):
    with pytest.raises(
        ValueError,
        match="was not found",
    ):
        fraud_setup["service"].ReviewFlag(-999999)
