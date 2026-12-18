from entity.account import Account


class CheckingAccount(Account):
    def __init__(self, account_id=None, customer_id=None, balance=0.0, overdraft_limit=0.0,
                 opened_date=None, status="Active"):
        if overdraft_limit < 0:
            raise ValueError("Overdraft limit cannot be negative.")
        if balance < -overdraft_limit:
            raise ValueError("Initial balance cannot exceed the overdraft limit.")
        super().__init__(account_id, customer_id, "Checking", balance, opened_date, status)
        self._overdraft_limit = overdraft_limit

    @property
    def overdraft_limit(self): return self._overdraft_limit
    @overdraft_limit.setter
    def overdraft_limit(self, value):
        if value < 0:
            raise ValueError("Overdraft limit cannot be negative.")
        if self._balance < -value:
            raise ValueError("New overdraft limit is below the current negative balance.")
        self._overdraft_limit = value

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self._balance + self._overdraft_limit:
            raise ValueError("Overdraft limit exceeded.")
        self._balance -= amount

    def account_details(self):
        return (f"Checking Account | ID: {self.account_id} | "
                f"Balance: {self.balance:.2f} | Overdraft Limit: {self.overdraft_limit:.2f}")
