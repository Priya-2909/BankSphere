
from datetime import date

from dao.service_interfaces import ICardService
from entity.card import Card
from exception.custom_exceptions import (
    AccountNotFoundError,
    CardExpiredError,
)
from util.db_connection import DBConnection


class DatabaseCardService(ICardService):
    """Manage cards stored in Microsoft SQL Server."""

    @staticmethod
    def _row_to_card(row):
        if row is None:
            return None

        return Card(
            card_id=row[0],
            account_id=row[1],
            card_number_masked=row[2],
            expiry_date=row[3],
            status=row[4],
        )

    def GetCardsByAccountId(self, accountId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT CardID, AccountID, CardNumberMasked,
                       ExpiryDate, Status
                FROM dbo.Card
                WHERE AccountID = ?
                ORDER BY CardID
                """,
                (accountId,),
            )
            return [
                self._row_to_card(row)
                for row in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def IssueCard(self, accountId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT Status
                FROM dbo.Account
                WHERE AccountID = ?
                """,
                (accountId,),
            )
            account = cursor.fetchone()

            if account is None:
                raise AccountNotFoundError(
                    f"Account {accountId} was not found."
                )

            if account[0] in ("Frozen", "Closed"):
                raise ValueError(
                    f"Cannot issue a card for a {account[0].lower()} account."
                )

            # Generate a masked placeholder, not a real card number.
            cursor.execute(
                """
                SELECT COALESCE(MAX(CardID), 0) + 1
                FROM dbo.Card
                """
            )
            next_card_id = cursor.fetchone()[0]
            masked_number = f"**** **** **** {next_card_id:04d}"
            expiry_date = date(date.today().year + 3, date.today().month, 1)

            cursor.execute(
                """
                INSERT INTO dbo.Card
                    (AccountID, CardNumberMasked, ExpiryDate, Status)
                OUTPUT INSERTED.CardID
                VALUES (?, ?, ?, ?)
                """,
                (accountId, masked_number, expiry_date, "Active"),
            )

            card_id = cursor.fetchone()[0]
            conn.commit()

            return Card(
                card_id=card_id,
                account_id=accountId,
                card_number_masked=masked_number,
                expiry_date=expiry_date,
                status="Active",
            )
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def BlockCard(self, cardId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                UPDATE dbo.Card
                SET Status = ?
                WHERE CardID = ?
                """,
                ("Blocked", cardId),
            )

            if cursor.rowcount == 0:
                conn.commit()
                raise ValueError(f"Card {cardId} was not found.")

            cursor.execute(
                """
                SELECT CardID, AccountID, CardNumberMasked,
                       ExpiryDate, Status
                FROM dbo.Card
                WHERE CardID = ?
                """,
                (cardId,),
            )
            card = self._row_to_card(cursor.fetchone())
            conn.commit()
            return card
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def Authorize(self, cardId, amount):
        if amount <= 0:
            raise ValueError("Authorization amount must be positive.")

        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT CardID, AccountID, CardNumberMasked,
                       ExpiryDate, Status
                FROM dbo.Card
                WHERE CardID = ?
                """,
                (cardId,),
            )
            card = self._row_to_card(cursor.fetchone())

            if card is None:
                raise ValueError(f"Card {cardId} was not found.")

            if card.is_expired():
                raise CardExpiredError(
                    f"Card {cardId} has expired."
                )

            return card.can_authorize_transaction()
        finally:
            cursor.close()
