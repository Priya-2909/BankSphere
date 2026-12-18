class Customer:
    def __init__(self, customer_id=None, first_name="", last_name="", email="", national_id="", accounts=None):
        self._customer_id = customer_id
        self._first_name = first_name
        self._last_name = last_name
        self._email = email
        self._national_id = national_id
        self._accounts = list(accounts) if accounts is not None else []

    @property
    def customer_id(self): return self._customer_id
    @customer_id.setter
    def customer_id(self, value): self._customer_id = value

    @property
    def first_name(self): return self._first_name
    @first_name.setter
    def first_name(self, value): self._first_name = value

    @property
    def last_name(self): return self._last_name
    @last_name.setter
    def last_name(self, value): self._last_name = value

    @property
    def email(self): return self._email
    @email.setter
    def email(self, value): self._email = value

    @property
    def national_id(self): return self._national_id
    @national_id.setter
    def national_id(self, value): self._national_id = value

    @property
    def accounts(self): return self._accounts
    @accounts.setter
    def accounts(self, value): self._accounts = list(value) if value is not None else []

    def open_account(self, account):
        if account not in self._accounts:
            self._accounts.append(account)
