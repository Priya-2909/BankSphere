
from collections import defaultdict
from datetime import date, datetime


class ReportGenerator:
    """Generate banking reports from in-memory collections."""

    def __init__(self, transactions=None, customers=None, fraud_flags=None):
        self.transactions = transactions if transactions is not None else []
        self.customers = customers if customers is not None else []
        self.fraud_flags = fraud_flags if fraud_flags is not None else []

    @staticmethod
    def _get_value(item, *names):
        """Read a value from a dictionary or an object."""
        for name in names:
            if isinstance(item, dict) and name in item:
                return item[name]
            if hasattr(item, name):
                return getattr(item, name)
        return None

    @staticmethod
    def _to_date(value):
        """Convert supported date values to date objects."""
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            return datetime.fromisoformat(value).date()
        raise ValueError("Invalid or missing date value")

    def get_account_statement(self, account_id, from_date, to_date):
        """Return transactions for an account within an inclusive date range."""
        start = self._to_date(from_date)
        end = self._to_date(to_date)

        if start > end:
            raise ValueError("from_date must not be after to_date")

        statement = []

        for transaction in self.transactions:
            transaction_account = self._get_value(
                transaction, "account_id", "AccountID", "AccountId"
            )
            transaction_date = self._get_value(
                transaction, "transaction_date", "TransactionDate"
            )

            if transaction_account != account_id or transaction_date is None:
                continue

            transaction_date = self._to_date(transaction_date)

            if start <= transaction_date <= end:
                statement.append(transaction)

        return sorted(
            statement,
            key=lambda item: self._to_date(
                self._get_value(item, "transaction_date", "TransactionDate")
            ),
        )

    def get_monthly_transaction_volume(self):
        """Count transactions by calendar month."""
        monthly_volume = defaultdict(int)

        for transaction in self.transactions:
            transaction_date = self._get_value(
                transaction, "transaction_date", "TransactionDate"
            )

            if transaction_date is None:
                continue

            month = self._to_date(transaction_date).strftime("%Y-%m")
            monthly_volume[month] += 1

        return dict(sorted(monthly_volume.items()))

    def get_top_spending_customers(self, limit=5):
        """Rank customers by outgoing transaction amounts."""
        if limit < 0:
            raise ValueError("limit cannot be negative")

        spending = defaultdict(float)

        for transaction in self.transactions:
            transaction_type = self._get_value(
                transaction, "transaction_type", "TransactionType"
            )
            account_id = self._get_value(
                transaction, "account_id", "AccountID", "AccountId"
            )
            amount = self._get_value(transaction, "amount", "Amount")

            if amount is None:
                continue

            if str(transaction_type).lower() not in {
                "withdrawal", "withdraw", "transfer", "debit"
            }:
                continue

            for customer in self.customers:
                customer_id = self._get_value(
                    customer, "customer_id", "CustomerID", "CustomerId"
                )
                customer_accounts = self._get_value(
                    customer, "accounts", "Accounts"
                )

                if customer_accounts is None:
                    continue

                account_ids = {
                    self._get_value(account, "account_id", "AccountID", "AccountId")
                    if not isinstance(account, (str, int))
                    else account
                    for account in customer_accounts
                }

                if account_id in account_ids:
                    spending[customer_id] += float(amount)
                    break

        ranked = sorted(spending.items(), key=lambda item: (-item[1], str(item[0])))
        return ranked[:limit]

    def get_unreviewed_fraud_flags(self):
        """Return fraud flags that have not been reviewed."""
        unreviewed = []

        for flag in self.fraud_flags:
            reviewed = self._get_value(flag, "reviewed", "Reviewed")

            if reviewed is False or reviewed is None:
                unreviewed.append(flag)

        return unreviewed
