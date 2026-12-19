
from datetime import date

import pytest

from report.report_generator import ReportGenerator


@pytest.fixture
def sample_data():
    transactions = [
        {
            "account_id": 101,
            "transaction_type": "deposit",
            "amount": 1000,
            "transaction_date": date(2026, 1, 10),
        },
        {
            "account_id": 101,
            "transaction_type": "withdrawal",
            "amount": 200,
            "transaction_date": date(2026, 1, 15),
        },
        {
            "account_id": 102,
            "transaction_type": "withdrawal",
            "amount": 500,
            "transaction_date": date(2026, 2, 5),
        },
    ]

    customers = [
        {"customer_id": 1, "accounts": [101]},
        {"customer_id": 2, "accounts": [102]},
    ]

    fraud_flags = [
        {"flag_id": 1, "reviewed": False},
        {"flag_id": 2, "reviewed": True},
    ]

    return ReportGenerator(transactions, customers, fraud_flags)


def test_account_statement_filters_account_and_dates(sample_data):
    result = sample_data.get_account_statement(
        101, date(2026, 1, 10), date(2026, 1, 15)
    )

    assert len(result) == 2
    assert all(item["account_id"] == 101 for item in result)


def test_account_statement_rejects_invalid_date_range(sample_data):
    with pytest.raises(ValueError):
        sample_data.get_account_statement(
            101, date(2026, 1, 20), date(2026, 1, 10)
        )


def test_monthly_transaction_volume(sample_data):
    result = sample_data.get_monthly_transaction_volume()

    assert result == {"2026-01": 2, "2026-02": 1}


def test_top_spending_customers(sample_data):
    result = sample_data.get_top_spending_customers()

    assert result == [(2, 500.0), (1, 200.0)]


def test_top_spending_rejects_negative_limit(sample_data):
    with pytest.raises(ValueError):
        sample_data.get_top_spending_customers(limit=-1)


def test_unreviewed_fraud_flags(sample_data):
    result = sample_data.get_unreviewed_fraud_flags()

    assert len(result) == 1
    assert result[0]["flag_id"] == 1


def test_empty_data_returns_empty_reports():
    generator = ReportGenerator()

    assert generator.get_account_statement(
        101, date(2026, 1, 1), date(2026, 1, 31)
    ) == []
    assert generator.get_monthly_transaction_volume() == {}
    assert generator.get_top_spending_customers() == []
    assert generator.get_unreviewed_fraud_flags() == []

def test_account_statement_returns_empty_for_date_range(sample_data):
    result = sample_data.get_account_statement(
        101, date(2026, 3, 1), date(2026, 3, 31)
    )

    assert result == []
