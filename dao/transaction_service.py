
from datetime import datetime

from dao.service_interfaces import ITransactionService
from entity.transaction import Transaction
from entity.transfer_transaction import TransferTransaction
from exception.custom_exceptions import (
    AccountNotFoundError,
    AccountFrozenError,
    InsufficientBalanceError,
    InvalidTransactionAmountError,
)


class TransactionService(ITransactionService):
    """Process transactions using in-memory collections."""

    def __init__(self, accounts=None, transactions=None):
        self.accounts = list(accounts) if accounts is not None else []
        self.transactions = (
            list(transactions) if transactions is not None else []
        )

    def _get_account(self, account_id):
        for account in self.accounts:
            if account.account_id == account_id:
                return account

        raise AccountNotFoundError(
            f"Account {account_id} was not found."
        )

    def _validate_account(self, account):
        if account.status in ("Frozen", "Closed"):
            raise AccountFrozenError(
                f"Account {account.account_id} is {account.status}."
            )

    def _record_transaction(self, account_id, transaction_type, amount,
                            related_account_id=None):
        transaction = Transaction(
            transaction_id=len(self.transactions) + 1,
            account_id=account_id,
            transaction_type=transaction_type,
            amount=amount,
            transaction_date=datetime.now(),
            related_account_id=related_account_id,
        )
        transaction.execute()
        self.transactions.append(transaction)
        return transaction

    def Deposit(self, accountId, amount):
        if amount <= 0:
            raise InvalidTransactionAmountError(
                "Deposit amount must be positive."
            )

        account = self._get_account(accountId)
        self._validate_account(account)
        account.deposit(amount)

        return self._record_transaction(
            accountId, "Deposit", amount
        )

    def Withdraw(self, accountId, amount):
        if amount <= 0:
            raise InvalidTransactionAmountError(
                "Withdrawal amount must be positive."
            )

        account = self._get_account(accountId)
        self._validate_account(account)

        try:
            account.withdraw(amount)
        except ValueError as error:
            if "balance" in str(error).lower() or "overdraft" in str(error).lower():
                raise InsufficientBalanceError(str(error)) from error
            raise InvalidTransactionAmountError(str(error)) from error

        return self._record_transaction(
            accountId, "Withdrawal", amount
        )

    def Transfer(self, fromAccountId, toAccountId, amount):
        if amount <= 0:
            raise InvalidTransactionAmountError(
                "Transfer amount must be positive."
            )

        if fromAccountId == toAccountId:
            raise ValueError("Source and destination accounts must differ.")

        source = self._get_account(fromAccountId)
        destination = self._get_account(toAccountId)

        self._validate_account(source)
        self._validate_account(destination)

        try:
            source.withdraw(amount)
        except ValueError as error:
            if "balance" in str(error).lower() or "overdraft" in str(error).lower():
                raise InsufficientBalanceError(str(error)) from error
            raise InvalidTransactionAmountError(str(error)) from error

        try:
            destination.deposit(amount)
        except Exception:
            source.deposit(amount)
            raise

        transaction = TransferTransaction(
            transaction_id=len(self.transactions) + 1,
            account_id=fromAccountId,
            amount=amount,
            related_account=destination,
        )
        transaction.execute()
        self.transactions.append(transaction)
        return transaction

    def GetStatement(self, accountId, fromDate, toDate):
        self._get_account(accountId)

        if fromDate > toDate:
            raise ValueError("fromDate cannot be later than toDate.")

        statement = [
            transaction
            for transaction in self.transactions
            if (
                (
                    transaction.account_id == accountId
                    or (
                        transaction.transaction_type.lower() == "transfer"
                        and transaction.related_account_id == accountId
                    )
                )
                and fromDate <= transaction.transaction_date <= toDate
            )
        ]

        return sorted(
            statement,
            key=lambda transaction: transaction.transaction_date,
        )
