
from datetime import datetime, timedelta

import pytest

from dao.fraud_detection_service import FraudDetectionService
from entity.transaction import Transaction
from exception.custom_exceptions import SuspiciousActivityError


def make_transfers(count=5, account_id=101):
    base_time = datetime(2026, 12, 18, 10, 0, 0)

    return [
        Transaction(
            transaction_id=i + 1,
            account_id=account_id,
            transaction_type="transfer",
            amount=100,
            transaction_date=base_time + timedelta(seconds=i * 20),
        )
        for i in range(count)
    ]


def test_five_rapid_transfers_create_fraud_flag():
    transactions = make_transfers()
    service = FraudDetectionService(transactions=transactions)

    with pytest.raises(SuspiciousActivityError):
        service.Evaluate(5)

    assert len(service.fraud_flags) == 1
    assert service.fraud_flags[0].transaction_id == 5


def test_fewer_than_five_transfers_do_not_create_flag():
    transactions = make_transfers(count=4)
    service = FraudDetectionService(transactions=transactions)

    result = service.Evaluate(4)

    assert result is None
    assert service.fraud_flags == []


def test_transfers_from_different_accounts_do_not_trigger_rule():
    transactions = make_transfers(count=4)
    transactions.append(
        Transaction(
            transaction_id=5,
            account_id=202,
            transaction_type="transfer",
            amount=100,
            transaction_date=transactions[0].transaction_date,
        )
    )
    service = FraudDetectionService(transactions=transactions)

    result = service.Evaluate(5)

    assert result is None
    assert service.fraud_flags == []


def test_get_unreviewed_flags():
    transactions = make_transfers()
    service = FraudDetectionService(transactions=transactions)

    with pytest.raises(SuspiciousActivityError):
        service.Evaluate(5)

    assert len(service.GetUnreviewedFlags()) == 1


def test_review_flag_removes_it_from_unreviewed_list():
    transactions = make_transfers()
    service = FraudDetectionService(transactions=transactions)

    with pytest.raises(SuspiciousActivityError):
        service.Evaluate(5)

    flag = service.ReviewFlag(1)

    assert flag.reviewed is True
    assert service.GetUnreviewedFlags() == []


def test_reviewing_same_flag_twice_is_rejected():
    transactions = make_transfers()
    service = FraudDetectionService(transactions=transactions)

    with pytest.raises(SuspiciousActivityError):
        service.Evaluate(5)

    service.ReviewFlag(1)

    with pytest.raises(ValueError):
        service.ReviewFlag(1)


def test_unknown_transaction_returns_none():
    service = FraudDetectionService()

    assert service.Evaluate(999) is None


def test_unknown_flag_is_rejected():
    service = FraudDetectionService()

    with pytest.raises(ValueError):
        service.ReviewFlag(999)

def test_transfers_spread_over_more_than_two_minutes_do_not_trigger_rule():
    base_time = datetime(2026, 12, 18, 10, 0, 0)

    transactions = [
        Transaction(
            transaction_id=i + 1,
            account_id=101,
            transaction_type="transfer",
            amount=100,
            transaction_date=base_time + timedelta(seconds=offset),
        )
        for i, offset in enumerate([0, 40, 80, 120, 160])
    ]

    service = FraudDetectionService(transactions=transactions)

    result = service.Evaluate(5)

    assert result is None
    assert service.fraud_flags == []
