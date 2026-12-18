
from datetime import date, timedelta

import pytest

from entity.customer import Customer
from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount
from entity.transaction import Transaction
from entity.transfer_transaction import TransferTransaction
from entity.card import Card
from entity.branch import Branch
from entity.fraud_flag import FraudFlag


# CUSTOMER TESTS

def test_customer_properties():
    obj = Customer()
    obj.customer_id = 1
    obj.first_name = "Priya"
    obj.last_name = "K"
    obj.email = "priya@example.com"
    obj.national_id = "NID001"
    obj.accounts = []

    assert obj.customer_id == 1
    assert obj.first_name == "Priya"
    assert obj.last_name == "K"
    assert obj.email == "priya@example.com"
    assert obj.national_id == "NID001"
    assert obj.accounts == []


def test_customer_can_open_account():
    customer = Customer()
    account = SavingsAccount(account_id=10)

    customer.open_account(account)

    assert account in customer.accounts


# ACCOUNT TESTS

def test_account_properties():
    obj = SavingsAccount()
    obj.account_id = 10
    obj.customer_id = 20
    obj.account_type = "Savings"
    obj.opened_date = date.today()
    obj.status = "Active"

    assert obj.account_id == 10
    assert obj.customer_id == 20
    assert obj.account_type == "Savings"
    assert obj.opened_date == date.today()
    assert obj.status == "Active"


def test_deposit_increases_balance():
    account = SavingsAccount(balance=100)

    account.deposit(50)

    assert account.balance == 150


@pytest.mark.parametrize("amount", [0, -10])
def test_deposit_rejects_non_positive_amount(amount):
    account = SavingsAccount(balance=100)

    with pytest.raises(ValueError):
        account.deposit(amount)


def test_withdraw_decreases_balance():
    account = SavingsAccount(balance=100)

    account.withdraw(40)

    assert account.balance == 60


def test_withdraw_rejects_insufficient_balance():
    account = SavingsAccount(balance=100)

    with pytest.raises(ValueError):
        account.withdraw(150)

    assert account.balance == 100


def test_balance_setter_rejects_negative_balance():
    account = SavingsAccount(balance=100)

    with pytest.raises(ValueError):
        account.balance = -1


# SAVINGS ACCOUNT TESTS

@pytest.mark.parametrize("rate", [0, 0.03, 1])
def test_savings_accepts_valid_interest_rates(rate):
    account = SavingsAccount(interest_rate=rate)

    assert account.interest_rate == rate


@pytest.mark.parametrize("rate", [-0.1, 1.1])
def test_savings_rejects_invalid_interest_rates(rate):
    with pytest.raises(ValueError):
        SavingsAccount(interest_rate=rate)


def test_savings_interest_rate_property():
    account = SavingsAccount()
    account.interest_rate = 0.05

    assert account.interest_rate == 0.05

    with pytest.raises(ValueError):
        account.interest_rate = 1.1


def test_savings_monthly_interest():
    account = SavingsAccount(balance=1200, interest_rate=0.12)

    account.apply_monthly_interest()

    assert account.balance == pytest.approx(1212)


# CHECKING ACCOUNT TESTS

def test_checking_account_properties():
    account = CheckingAccount(overdraft_limit=500)
    account.overdraft_limit = 700

    assert account.overdraft_limit == 700

    with pytest.raises(ValueError):
        account.overdraft_limit = -1


def test_checking_account_can_use_overdraft():
    account = CheckingAccount(balance=100, overdraft_limit=200)

    account.withdraw(250)

    assert account.balance == -150


def test_checking_account_rejects_excessive_overdraft():
    account = CheckingAccount(balance=100, overdraft_limit=200)

    with pytest.raises(ValueError):
        account.withdraw(301)

    assert account.balance == 100


# TRANSACTION TESTS

def test_transaction_properties():
    transaction = Transaction(amount=100)
    transaction.transaction_id = 1
    transaction.account_id = 2
    transaction.transaction_type = "Deposit"
    transaction.amount = 200
    transaction.transaction_date = date.today()
    transaction.related_account_id = 3

    assert transaction.transaction_id == 1
    assert transaction.account_id == 2
    assert transaction.transaction_type == "Deposit"
    assert transaction.amount == 200
    assert transaction.transaction_date == date.today()
    assert transaction.related_account_id == 3

    with pytest.raises(ValueError):
        transaction.amount = 0


@pytest.mark.parametrize("amount", [0, -10])
def test_transaction_rejects_non_positive_amount(amount):
    with pytest.raises(ValueError):
        Transaction(amount=amount)


def test_transaction_can_be_executed_and_reversed():
    transaction = Transaction(amount=100)

    transaction.execute()
    transaction.reverse()


# TRANSFER TESTS

def test_transfer_related_account_property():
    source = SavingsAccount(account_id=1)
    destination = SavingsAccount(account_id=2)

    transfer = TransferTransaction(
        account_id=1,
        amount=100,
        related_account=destination,
    )

    assert transfer.related_account is destination

    with pytest.raises(ValueError):
        transfer.related_account = source


def test_transfer_rejects_same_source_and_destination():
    source = SavingsAccount(account_id=1)

    with pytest.raises(ValueError):
        TransferTransaction(
            account_id=1,
            amount=100,
            related_account=source,
        )


def test_transfer_requires_destination_to_execute():
    transfer = TransferTransaction(account_id=1, amount=100)

    with pytest.raises(ValueError):
        transfer.execute()


# CARD TESTS

def test_card_properties():
    card = Card()
    card.card_id = 1
    card.account_id = 10
    card.card_number_masked = "**** **** **** 1234"
    card.expiry_date = date.today()
    card.status = "Active"

    assert card.card_id == 1
    assert card.account_id == 10
    assert card.card_number_masked == "**** **** **** 1234"
    assert card.expiry_date == date.today()
    assert card.status == "Active"


def test_blocked_card_cannot_authorize():
    card = Card(
        card_id=1,
        account_id=10,
        expiry_date=date.today() + timedelta(days=30),
    )

    card.block()

    assert card.status == "Blocked"
    assert not card.can_authorize_transaction()


def test_expired_card_cannot_authorize():
    card = Card(
        card_id=1,
        account_id=10,
        expiry_date=date.today() - timedelta(days=1),
    )

    assert card.is_expired()
    assert not card.can_authorize_transaction()


# BRANCH TESTS

def test_branch_properties():
    branch = Branch()
    branch.branch_id = 1
    branch.branch_name = "Chennai Main"
    branch.city = "Chennai"

    assert branch.branch_id == 1
    assert branch.branch_name == "Chennai Main"
    assert branch.city == "Chennai"


# FRAUD FLAG TESTS

def test_fraud_flag_properties():
    flag = FraudFlag()
    flag.flag_id = 1
    flag.transaction_id = 100
    flag.reason = "Unusual transaction"

    assert flag.flag_id == 1
    assert flag.transaction_id == 100
    assert flag.reason == "Unusual transaction"


def test_fraud_flag_can_be_reviewed():
    flag = FraudFlag(flag_id=1, transaction_id=100)

    flag.mark_reviewed()

    assert flag.reviewed


def test_fraud_flag_cannot_be_reviewed_twice():
    flag = FraudFlag(flag_id=1, transaction_id=100)
    flag.mark_reviewed()

    with pytest.raises(ValueError):
        flag.mark_reviewed()


def test_reviewed_flag_cannot_be_reset():
    flag = FraudFlag(flag_id=1, transaction_id=100)
    flag.mark_reviewed()

    with pytest.raises(ValueError):
        flag.reviewed = False
