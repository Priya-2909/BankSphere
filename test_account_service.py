
import pytest

from dao.account_service import AccountService
from entity.savings_account import SavingsAccount
from exception.custom_exceptions import AccountNotFoundError


def test_open_and_find_account():
    service = AccountService()
    account = SavingsAccount(account_id=101, customer_id=1, balance=500)

    service.OpenAccount(account)

    assert service.GetAccountById(101) is account
    assert service.GetAccountsByCustomerId(1) == [account]


def test_duplicate_account_id_is_rejected():
    service = AccountService()
    service.OpenAccount(
        SavingsAccount(account_id=101, customer_id=1, balance=500)
    )

    with pytest.raises(ValueError):
        service.OpenAccount(
            SavingsAccount(account_id=101, customer_id=2, balance=300)
        )


def test_update_account():
    service = AccountService([
        SavingsAccount(account_id=101, customer_id=1, balance=500)
    ])
    updated = SavingsAccount(
        account_id=101, customer_id=1, balance=800
    )

    assert service.UpdateAccount(updated) is updated
    assert service.GetAccountById(101).balance == 800


def test_close_account():
    service = AccountService([
        SavingsAccount(account_id=101, customer_id=1, balance=500)
    ])

    closed = service.CloseAccount(101)

    assert closed.status == "Closed"


def test_close_missing_account():
    service = AccountService()

    with pytest.raises(AccountNotFoundError):
        service.CloseAccount(999)


def test_update_missing_account():
    service = AccountService()
    account = SavingsAccount(
        account_id=101, customer_id=1, balance=500
    )

    assert service.UpdateAccount(account) is None
