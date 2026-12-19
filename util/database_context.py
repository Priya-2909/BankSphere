
from util.db_connection import DBConnection


class DatabaseContext:

    @staticmethod
    def fetch_one(query, params=()):
        connection = DBConnection.getConnection()
        cursor = connection.cursor()

        try:
            cursor.execute(query, params)
            return cursor.fetchone()
        finally:
            cursor.close()

    @staticmethod
    def fetch_all(query, params=()):
        connection = DBConnection.getConnection()
        cursor = connection.cursor()

        try:
            cursor.execute(query, params)
            return cursor.fetchall()
        finally:
            cursor.close()

    @staticmethod
    def execute(query, params=()):
        connection = DBConnection.getConnection()
        cursor = connection.cursor()

        try:
            cursor.execute(query, params)
            connection.commit()
            return cursor.rowcount
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
