
class InsufficientBalanceError(Exception):
    pass


class InvalidTransactionAmountError(Exception):
    pass


class AccountFrozenError(Exception):
    pass


class DuplicateCustomerError(Exception):
    pass


class CardExpiredError(Exception):
    pass


class AccountNotFoundError(Exception):
    pass


class SuspiciousActivityError(Exception):
    pass


class DatabaseConnectionError(Exception):
    pass
