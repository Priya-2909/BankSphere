
import pyodbc
import pytest
from unittest.mock import Mock, patch

from exception.custom_exceptions import DatabaseConnectionError
from util.db_connection import DBConnection


@pytest.fixture(autouse=True)
def reset_connection():
    DBConnection.connection = None
    yield
    DBConnection.connection = None


def test_connection_failure_raises_custom_exception():
    with patch(
        "util.db_connection.PropertyUtil.getPropertyString",
        return_value="fake connection string"
    ), patch(
        "util.db_connection.pyodbc.connect",
        side_effect=pyodbc.Error("Simulated connection failure")
    ):
        with pytest.raises(
            DatabaseConnectionError,
            match="Failed to connect to BankSphereDB"
        ):
            DBConnection.getConnection()


def test_connection_failure_preserves_original_error():
    with patch(
        "util.db_connection.PropertyUtil.getPropertyString",
        return_value="fake connection string"
    ), patch(
        "util.db_connection.pyodbc.connect",
        side_effect=pyodbc.Error("Simulated connection failure")
    ):
        with pytest.raises(DatabaseConnectionError) as error:
            DBConnection.getConnection()

    assert isinstance(error.value.__cause__, pyodbc.Error)


def test_successful_connection_is_reused():
    fake_connection = Mock()

    with patch(
        "util.db_connection.PropertyUtil.getPropertyString",
        return_value="fake connection string"
    ), patch(
        "util.db_connection.pyodbc.connect",
        return_value=fake_connection
    ) as mock_connect:
        first = DBConnection.getConnection()
        second = DBConnection.getConnection()

    assert first is fake_connection
    assert second is fake_connection
    mock_connect.assert_called_once_with(
        "fake connection string",
        timeout=5
    )


def test_close_connection_closes_and_resets_connection():
    fake_connection = Mock()
    DBConnection.connection = fake_connection

    DBConnection.closeConnection()

    fake_connection.close.assert_called_once()
    assert DBConnection.connection is None


def test_close_connection_when_no_connection_exists():
    DBConnection.connection = None

    DBConnection.closeConnection()

    assert DBConnection.connection is None

