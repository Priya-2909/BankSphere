from abc import ABC, abstractmethod
from datetime import date


class Account(ABC):
    def __init__(self, account_id=None, customer_id=None, account_type="", balance=0.0,
                 opened_date=None, status="Active"):
        if balance < 0 and account_type != "Checking":
            raise ValueError("Initial account balance cannot be negative.")
        self._account_id = account_id
        self._customer_id = customer_id
        self._account_type = account_type
        self._balance = balance
        self._opened_date = opened_date or date.today()
        self._status = status

    @property
    def account_id(self): return self._account_id
    @account_id.setter
    def account_id(self, value): self._account_id = value

    @property
    def customer_id(self): return self._customer_id
    @customer_id.setter
    def customer_id(self, value): self._customer_id = value

    @property
    def account_type(self): return self._account_type
    @account_type.setter
    def account_type(self, value):
        # A negative balance is only valid for a checking account.
        if value != "Checking" and self._balance < 0:
            raise ValueError("A non-checking account cannot have a negative balance.")
        self._account_type = value

    @property
    def balance(self): return self._balance
    @balance.setter
    def balance(self, value):
        if value < 0:
            if self._account_type != "Checking":
                raise ValueError("Account balance cannot be negative.")
            overdraft_limit = getattr(self, "_overdraft_limit", 0.0)
            if value < -overdraft_limit:
                raise ValueError("Balance cannot exceed the overdraft limit.")
        self._balance = value

    @property
    def opened_date(self): return self._opened_date
    @opened_date.setter
    def opened_date(self, value): self._opened_date = value

    @property
    def status(self): return self._status
    @status.setter
    def status(self, value): self._status = value

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self._balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self._balance:
            raise ValueError("Insufficient balance.")
        self._balance -= amount

    @abstractmethod
    def account_details(self):
        pass
