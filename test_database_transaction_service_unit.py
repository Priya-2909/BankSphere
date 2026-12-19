
import pytest
from unittest.mock import patch

from dao.database_transaction_service import DatabaseTransactionService
from exception.custom_exceptions import InvalidTransactionAmountError


@pytest.mark.parametrize("amount", [0, -1, -100])
@patch("dao.database_transaction_service.DBConnection.getConnection")
def test_deposit_rejects_invalid_amount_without_database(
    mock_connection, amount
):
    service = DatabaseTransactionService()

    with pytest.raises(InvalidTransactionAmountError):
        service.Deposit(101, amount)

    mock_connection.assert_not_called()


@pytest.mark.parametrize("amount", [0, -1, -100])
@patch("dao.database_transaction_service.DBConnection.getConnection")
def test_withdraw_rejects_invalid_amount_without_database(
    mock_connection, amount
):
    service = DatabaseTransactionService()

    with pytest.raises(InvalidTransactionAmountError):
        service.Withdraw(101, amount)

    mock_connection.assert_not_called()
