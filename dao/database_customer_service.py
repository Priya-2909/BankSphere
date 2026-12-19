
import pyodbc

from dao.service_interfaces import ICustomerService
from entity.customer import Customer
from exception.custom_exceptions import DuplicateCustomerError
from util.db_connection import DBConnection


class DatabaseCustomerService(ICustomerService):
    """Manage customers stored in Microsoft SQL Server."""

    @staticmethod
    def _row_to_customer(row):
        if row is None:
            return None

        return Customer(
            customer_id=row[0],
            first_name=row[1],
            last_name=row[2],
            email=row[3],
            national_id=row[4],
        )

    def GetCustomerById(self, customerId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT CustomerID, FirstName, LastName, Email, NationalID
                FROM Customer
                WHERE CustomerID = ?
                """,
                (customerId,),
            )
            return self._row_to_customer(cursor.fetchone())
        finally:
            cursor.close()

    def GetCustomerByNationalId(self, nationalId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT CustomerID, FirstName, LastName, Email, NationalID
                FROM Customer
                WHERE NationalID = ?
                """,
                (nationalId,),
            )
            return self._row_to_customer(cursor.fetchone())
        finally:
            cursor.close()

    def RegisterCustomer(self, customerData):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT CustomerID
                FROM Customer
                WHERE NationalID = ?
                """,
                (customerData.national_id,),
            )

            if cursor.fetchone() is not None:
                raise DuplicateCustomerError(
                    "A customer with this NationalID already exists."
                )

            cursor.execute(
                """
                INSERT INTO Customer
                    (FirstName, LastName, Email, NationalID)
                OUTPUT INSERTED.CustomerID
                VALUES (?, ?, ?, ?)
                """,
                (
                    customerData.first_name,
                    customerData.last_name,
                    customerData.email,
                    customerData.national_id,
                ),
            )

            customer_id = cursor.fetchone()[0]
            conn.commit()

            customerData.customer_id = customer_id
            return customerData

        except pyodbc.IntegrityError as error:
            conn.rollback()
            raise DuplicateCustomerError(
                "The customer NationalID or Email already exists."
            ) from error
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def UpdateCustomer(self, customerData):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT CustomerID
                FROM Customer
                WHERE NationalID = ? AND CustomerID <> ?
                """,
                (customerData.national_id, customerData.customer_id),
            )

            if cursor.fetchone() is not None:
                raise DuplicateCustomerError(
                    "A customer with this NationalID already exists."
                )

            cursor.execute(
                """
                UPDATE Customer
                SET FirstName = ?,
                    LastName = ?,
                    Email = ?,
                    NationalID = ?
                WHERE CustomerID = ?
                """,
                (
                    customerData.first_name,
                    customerData.last_name,
                    customerData.email,
                    customerData.national_id,
                    customerData.customer_id,
                ),
            )

            updated = cursor.rowcount > 0
            conn.commit()

            return customerData if updated else None

        except pyodbc.IntegrityError as error:
            conn.rollback()
            raise DuplicateCustomerError(
                "The customer NationalID or Email already exists."
            ) from error
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def DeleteCustomer(self, customerId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "DELETE FROM Customer WHERE CustomerID = ?",
                (customerId,),
            )

            deleted = cursor.rowcount > 0
            conn.commit()
            return deleted

        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
