from entity.account import Account


class SavingsAccount(Account):
    def __init__(self, account_id=None, customer_id=None, balance=0.0, interest_rate=0.03,
                 opened_date=None, status="Active"):
        super().__init__(account_id, customer_id, "Savings", balance, opened_date, status)
        self.interest_rate = interest_rate

    @property
    def interest_rate(self): return self._interest_rate
    @interest_rate.setter
    def interest_rate(self, value):
        if not 0 <= value <= 1:
            raise ValueError("Interest rate must be between 0 and 1.")
        self._interest_rate = value

    def apply_monthly_interest(self):
        interest = self._balance * self._interest_rate / 12
        self._balance += interest
        return interest

    def account_details(self):
        return (f"Savings Account | ID: {self.account_id} | "
                f"Balance: {self.balance:.2f} | Interest Rate: {self.interest_rate}")
