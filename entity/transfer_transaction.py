from entity.transaction import Transaction


class TransferTransaction(Transaction):
    def __init__(self, transaction_id=None, account_id=None, amount=0.0,
                 related_account=None, transaction_date=None):
        if related_account is not None and account_id == related_account.account_id:
            raise ValueError("Source and destination accounts must be different.")
        super().__init__(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_type="Transfer",
            amount=amount,
            transaction_date=transaction_date,
            related_account_id=related_account.account_id if related_account is not None else None,
        )
        self._related_account = related_account

    @property
    def related_account(self): return self._related_account
    @related_account.setter
    def related_account(self, value):
        if value is not None and self.account_id == value.account_id:
            raise ValueError("Source and destination accounts must be different.")
        self._related_account = value
        self.related_account_id = value.account_id if value is not None else None

    def execute(self):
        if self._related_account is None:
            raise ValueError("Destination account is required.")
        return "Transfer ready for processing."
