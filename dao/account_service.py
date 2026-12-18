
from dao.service_interfaces import IAccountService
from exception.custom_exceptions import AccountNotFoundError


class AccountService(IAccountService):
    """Manage accounts using an in-memory collection."""

    def __init__(self, accounts=None):
        self.accounts = list(accounts) if accounts is not None else []

    def GetAccountById(self, accountId):
        for account in self.accounts:
            if account.account_id == accountId:
                return account
        return None

    def GetAccountsByCustomerId(self, customerId):
        return [
            account
            for account in self.accounts
            if account.customer_id == customerId
        ]

    def OpenAccount(self, accountData):
        existing = self.GetAccountById(accountData.account_id)

        if existing is not None:
            raise ValueError("An account with this ID already exists.")

        self.accounts.append(accountData)
        return accountData

    def UpdateAccount(self, accountData):
        for index, account in enumerate(self.accounts):
            if account.account_id == accountData.account_id:
                self.accounts[index] = accountData
                return accountData

        return None

    def CloseAccount(self, accountId):
        account = self.GetAccountById(accountId)

        if account is None:
            raise AccountNotFoundError(
                f"Account {accountId} was not found."
            )

        account.status = "Closed"
        return account
