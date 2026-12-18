from datetime import datetime


class FraudFlag:
    def __init__(self, flag_id=None, transaction_id=None, reason="",
                 flagged_on=None, reviewed=False):
        self._flag_id = flag_id
        self._transaction_id = transaction_id
        self._reason = reason
        self._flagged_on = flagged_on or datetime.now()
        self._reviewed = bool(reviewed)

    @property
    def flag_id(self): return self._flag_id
    @flag_id.setter
    def flag_id(self, value): self._flag_id = value

    @property
    def transaction_id(self): return self._transaction_id
    @transaction_id.setter
    def transaction_id(self, value): self._transaction_id = value

    @property
    def reason(self): return self._reason
    @reason.setter
    def reason(self, value): self._reason = value

    @property
    def flagged_on(self): return self._flagged_on
    @flagged_on.setter
    def flagged_on(self, value): self._flagged_on = value

    @property
    def reviewed(self): return self._reviewed
    @reviewed.setter
    def reviewed(self, value):
        if self._reviewed and bool(value):
            raise ValueError("This fraud flag has already been reviewed.")
        if self._reviewed and not bool(value):
            raise ValueError("A reviewed fraud flag cannot be reset.")
        self._reviewed = bool(value)

    def mark_reviewed(self):
        if self._reviewed:
            raise ValueError("This fraud flag has already been reviewed.")
        self._reviewed = True
