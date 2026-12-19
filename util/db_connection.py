
import pyodbc

from util.property_util import PropertyUtil
from exception.custom_exceptions import DatabaseConnectionError


class DBConnection:
    connection = None

    @staticmethod
    def getConnection():
        if DBConnection.connection is None:
            try:
                connection_string = PropertyUtil.getPropertyString()
                DBConnection.connection = pyodbc.connect(
                    connection_string,
                    timeout=5
                )
            except pyodbc.Error as error:
                raise DatabaseConnectionError(
                    f"Failed to connect to BankSphereDB: {error}"
                ) from error

        return DBConnection.connection

    @staticmethod
    def closeConnection():
        if DBConnection.connection is not None:
            DBConnection.connection.close()
            DBConnection.connection = None
