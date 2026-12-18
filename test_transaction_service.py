
from datetime import datetime

import pytest

from dao.transaction_service import TransactionService
from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount
from exception.custom_exceptions import (
    AccountNotFoundError,
    AccountFrozenError,
    InsufficientBalanceError,
    InvalidTransactionAmountError,
)


@pytest.fixture
def service():
    accounts = [
        SavingsAccount(account_id=101, customer_id=1, balance=1000),
        CheckingAccount(
            account_id=102,
            customer_id=2,
            balance=500,
            overdraft_limit=200,
        ),
    ]
    return TransactionService(accounts=accounts)


def test_deposit(service):
    transaction = service.Deposit(101, 200)

    assert service.accounts[0].balance == 1200
    assert transaction.transaction_type == "Deposit"


def test_withdraw(service):
    transaction = service.Withdraw(101, 300)

    assert service.accounts[0].balance == 700
    assert transaction.transaction_type == "Withdrawal"


def test_transfer(service):
    transaction = service.Transfer(101, 102, 200)

    assert service.accounts[0].balance == 800
    assert service.accounts[1].balance == 700
    assert transaction.related_account_id == 102


def test_negative_deposit_rejected(service):
    with pytest.raises(InvalidTransactionAmountError):
        service.Deposit(101, -50)


def test_insufficient_balance_rejected(service):
    with pytest.raises(InsufficientBalanceError):
        service.Withdraw(101, 5000)


def test_missing_account_rejected(service):
    with pytest.raises(AccountNotFoundError):
        service.Deposit(999, 100)


def test_frozen_account_rejected(service):
    service.accounts[0].status = "Frozen"

    with pytest.raises(AccountFrozenError):
        service.Deposit(101, 100)


def test_get_statement(service):
    service.Deposit(101, 100)
    service.Withdraw(101, 50)

    statement = service.GetStatement(
        101,
        datetime(2000, 1, 1),
        datetime(2100, 1, 1),
    )

    assert len(statement) == 2
