
from datetime import date

from dao.service_interfaces import ICardService
from entity.card import Card
from exception.custom_exceptions import (
    AccountNotFoundError,
    CardExpiredError,
)


class CardService(ICardService):
    """Manage cards using in-memory collections."""

    def __init__(self, accounts=None, cards=None):
        self.accounts = list(accounts) if accounts is not None else []
        self.cards = list(cards) if cards is not None else []

    def GetCardsByAccountId(self, accountId):
        return [
            card for card in self.cards
            if card.account_id == accountId
        ]

    def IssueCard(self, accountId):
        account = next(
            (a for a in self.accounts if a.account_id == accountId),
            None,
        )

        if account is None:
            raise AccountNotFoundError(
                f"Account {accountId} was not found."
            )

        if account.status in ("Frozen", "Closed"):
            raise ValueError(
                f"Cannot issue a card for a {account.status.lower()} account."
            )

        card_id = max(
            (card.card_id or 0 for card in self.cards),
            default=0,
        ) + 1

        card = Card(
            card_id=card_id,
            account_id=accountId,
            card_number_masked=f"**** **** **** {card_id:04d}",
            expiry_date=date(date.today().year + 3, date.today().month, 1),
        )

        self.cards.append(card)
        return card

    def BlockCard(self, cardId):
        card = next(
            (c for c in self.cards if c.card_id == cardId),
            None,
        )

        if card is None:
            raise ValueError(f"Card {cardId} was not found.")

        card.block()
        return card

    def Authorize(self, cardId, amount):
        card = next(
            (c for c in self.cards if c.card_id == cardId),
            None,
        )

        if card is None:
            raise ValueError(f"Card {cardId} was not found.")

        if amount <= 0:
            raise ValueError("Authorization amount must be positive.")

        if card.is_expired():
            raise CardExpiredError(
                f"Card {cardId} has expired."
            )

        if not card.can_authorize_transaction():
            return False

        return True
