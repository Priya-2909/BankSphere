
from dao.service_interfaces import ICustomerService
from exception.custom_exceptions import DuplicateCustomerError


class CustomerService(ICustomerService):
    """Manage customers using an in-memory collection."""

    def __init__(self, customers=None):
        self.customers = list(customers) if customers is not None else []

    def GetCustomerById(self, customerId):
        for customer in self.customers:
            if customer.customer_id == customerId:
                return customer
        return None

    def GetCustomerByNationalId(self, nationalId):
        for customer in self.customers:
            if customer.national_id == nationalId:
                return customer
        return None

    def RegisterCustomer(self, customerData):
        existing = self.GetCustomerByNationalId(
            customerData.national_id
        )

        if existing is not None:
            raise DuplicateCustomerError(
                "A customer with this NationalID already exists."
            )

        self.customers.append(customerData)
        return customerData

    def UpdateCustomer(self, customerData):
        for index, customer in enumerate(self.customers):
            if customer.customer_id == customerData.customer_id:
                for existing in self.customers:
                    if (
                        existing.customer_id != customerData.customer_id
                        and existing.national_id == customerData.national_id
                    ):
                        raise DuplicateCustomerError(
                            "A customer with this NationalID already exists."
                        )

                self.customers[index] = customerData
                return customerData

        return None

    def DeleteCustomer(self, customerId):
        customer = self.GetCustomerById(customerId)

        if customer is None:
            return False

        self.customers.remove(customer)
        return True
