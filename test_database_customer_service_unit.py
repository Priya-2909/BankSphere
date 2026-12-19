
from unittest.mock import Mock, patch

from dao.database_customer_service import DatabaseCustomerService


@patch("dao.database_customer_service.DBConnection.getConnection")
def test_get_customer_by_id_without_real_database(mock_connection):
    connection = Mock()
    cursor = Mock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor

    cursor.fetchone.return_value = (
        101, "Priya", "Kumar", "priya@example.com", "NID123"
    )

    customer = DatabaseCustomerService().GetCustomerById(101)

    assert customer.customer_id == 101
    assert customer.first_name == "Priya"
    cursor.execute.assert_called_once()
    assert cursor.execute.call_args.args[1] == (101,)
    cursor.close.assert_called_once()


@patch("dao.database_customer_service.DBConnection.getConnection")
def test_missing_customer_without_real_database(mock_connection):
    connection = Mock()
    cursor = Mock()
    mock_connection.return_value = connection
    connection.cursor.return_value = cursor
    cursor.fetchone.return_value = None

    customer = DatabaseCustomerService().GetCustomerById(999)

    assert customer is None
    cursor.close.assert_called_once()
