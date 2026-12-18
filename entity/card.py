from datetime import date


class Card:
    def __init__(self, card_id=None, account_id=None, card_number_masked="",
                 expiry_date=None, status="Active"):
        self._card_id = card_id
        self._account_id = account_id
        self._card_number_masked = card_number_masked
        self._expiry_date = expiry_date
        self._status = status

    @property
    def card_id(self): return self._card_id
    @card_id.setter
    def card_id(self, value): self._card_id = value

    @property
    def account_id(self): return self._account_id
    @account_id.setter
    def account_id(self, value): self._account_id = value

    @property
    def card_number_masked(self): return self._card_number_masked
    @card_number_masked.setter
    def card_number_masked(self, value): self._card_number_masked = value

    @property
    def expiry_date(self): return self._expiry_date
    @expiry_date.setter
    def expiry_date(self, value): self._expiry_date = value

    @property
    def status(self): return self._status
    @status.setter
    def status(self, value): self._status = value

    def block(self):
        self._status = "Blocked"

    def is_expired(self):
        return self._expiry_date is not None and self._expiry_date < date.today()

    def can_authorize_transaction(self):
        return self._status != "Blocked" and not self.is_expired()
