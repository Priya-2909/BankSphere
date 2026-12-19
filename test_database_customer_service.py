
from uuid import uuid4

import pytest

from dao.database_customer_service import DatabaseCustomerService
from entity.customer import Customer
from exception.custom_exceptions import DuplicateCustomerError
from util.db_connection import DBConnection


@pytest.fixture
def customer_setup():
    connection = DBConnection.getConnection()
    cursor = connection.cursor()
    token = uuid4().hex
    customer_id = None

    try:
        cursor.execute(
            """
            INSERT INTO dbo.Customer
                (FirstName, LastName, Email, NationalID)
            OUTPUT INSERTED.CustomerID
            VALUES (?, ?, ?, ?)
            """,
            ("Test", "Customer", f"{token}@example.test", token[:10]),
        )
        customer_id = cursor.fetchone()[0]
        connection.commit()

        yield {
            "service": DatabaseCustomerService(),
            "customer_id": customer_id,
            "email": f"{token}@example.test",
            "national_id": token[:10],
        }
    finally:
        connection.rollback()
        if customer_id is not None:
            cursor.execute(
                "DELETE FROM dbo.Customer WHERE CustomerID = ?",
                (customer_id,),
            )
            connection.commit()
        cursor.close()
        DBConnection.closeConnection()


def test_get_customer_by_id(customer_setup):
    customer = customer_setup["service"].GetCustomerById(
        customer_setup["customer_id"]
    )
    assert customer is not None
    assert customer.customer_id == customer_setup["customer_id"]


def test_get_customer_by_national_id(customer_setup):
    customer = customer_setup["service"].GetCustomerByNationalId(
        customer_setup["national_id"]
    )
    assert customer is not None
    assert customer.customer_id == customer_setup["customer_id"]


def test_get_missing_customer_returns_none(customer_setup):
    assert customer_setup["service"].GetCustomerById(-999999) is None


def test_register_customer(customer_setup):
    token = uuid4().hex
    customer = Customer(
        first_name="New",
        last_name="Customer",
        email=f"{token}@example.test",
        national_id=token[:10],
    )
    try:
        registered = customer_setup["service"].RegisterCustomer(customer)
        assert registered.customer_id is not None
        assert (
            customer_setup["service"]
            .GetCustomerById(registered.customer_id)
            .email
            == customer.email
        )
    finally:
        if customer.customer_id is not None:
            connection = DBConnection.getConnection()
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM dbo.Customer WHERE CustomerID = ?",
                (customer.customer_id,),
            )
            connection.commit()
            cursor.close()


def test_register_duplicate_national_id(customer_setup):
    service = customer_setup["service"]
    token = uuid4().hex
    duplicate = Customer(
        first_name="Duplicate",
        last_name="Customer",
        email=f"{token}@example.test",
        national_id=customer_setup["national_id"],
    )
    with pytest.raises(DuplicateCustomerError):
        service.RegisterCustomer(duplicate)


def test_update_customer(customer_setup):
    service = customer_setup["service"]
    customer = service.GetCustomerById(customer_setup["customer_id"])
    customer.first_name = "Updated"
    updated = service.UpdateCustomer(customer)

    assert updated is not None
    assert service.GetCustomerById(customer.customer_id).first_name == "Updated"


def test_delete_customer(customer_setup):
    token = uuid4().hex
    customer = Customer(
        first_name="Delete",
        last_name="Test",
        email=f"{token}@example.test",
        national_id=token[:10],
    )
    service = customer_setup["service"]
    registered = service.RegisterCustomer(customer)
    assert service.DeleteCustomer(registered.customer_id) is True
    assert service.GetCustomerById(registered.customer_id) is None
