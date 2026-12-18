
import pytest

from dao.customer_service import CustomerService
from entity.customer import Customer
from exception.custom_exceptions import DuplicateCustomerError


def test_register_and_find_customer():
    service = CustomerService()
    customer = Customer(
        customer_id=1,
        first_name="Priya",
        national_id="NID001",
    )

    service.RegisterCustomer(customer)

    assert service.GetCustomerById(1) is customer
    assert service.GetCustomerByNationalId("NID001") is customer


def test_duplicate_national_id_is_rejected():
    service = CustomerService()
    service.RegisterCustomer(
        Customer(customer_id=1, national_id="NID001")
    )

    with pytest.raises(DuplicateCustomerError):
        service.RegisterCustomer(
            Customer(customer_id=2, national_id="NID001")
        )


def test_update_customer():
    service = CustomerService([
        Customer(customer_id=1, national_id="NID001")
    ])
    updated = Customer(
        customer_id=1,
        first_name="Updated",
        national_id="NID002",
    )

    assert service.UpdateCustomer(updated) is updated
    assert service.GetCustomerByNationalId("NID002") is updated


def test_delete_customer():
    service = CustomerService([
        Customer(customer_id=1, national_id="NID001")
    ])

    assert service.DeleteCustomer(1) is True
    assert service.GetCustomerById(1) is None
    assert service.DeleteCustomer(999) is False
