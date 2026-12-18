
from datetime import date, timedelta

import pytest

from dao.card_service import CardService
from entity.card import Card
from entity.savings_account import SavingsAccount
from exception.custom_exceptions import (
    AccountNotFoundError,
    CardExpiredError,
)


def test_issue_and_find_card():
    account = SavingsAccount(account_id=101, customer_id=1, balance=500)
    service = CardService(accounts=[account])

    card = service.IssueCard(101)

    assert card.account_id == 101
    assert service.GetCardsByAccountId(101) == [card]


def test_issue_card_for_missing_account():
    service = CardService()

    with pytest.raises(AccountNotFoundError):
        service.IssueCard(999)


def test_block_card():
    card = Card(card_id=1, account_id=101)
    service = CardService(cards=[card])

    service.BlockCard(1)

    assert card.status == "Blocked"
    assert service.Authorize(1, 100) is False


def test_expired_card_rejected():
    card = Card(
        card_id=1,
        account_id=101,
        expiry_date=date.today() - timedelta(days=1),
    )
    service = CardService(cards=[card])

    with pytest.raises(CardExpiredError):
        service.Authorize(1, 100)


def test_invalid_authorization_amount():
    card = Card(
        card_id=1,
        account_id=101,
        expiry_date=date.today() + timedelta(days=30),
    )
    service = CardService(cards=[card])

    with pytest.raises(ValueError):
        service.Authorize(1, 0)
