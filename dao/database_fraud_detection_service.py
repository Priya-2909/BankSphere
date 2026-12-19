
from datetime import timedelta

from dao.service_interfaces import IFraudDetectionService
from entity.fraud_flag import FraudFlag
from exception.custom_exceptions import SuspiciousActivityError
from util.db_connection import DBConnection


class DatabaseFraudDetectionService(IFraudDetectionService):
    """Detect and review suspicious transfers stored in SQL Server."""

    RAPID_TRANSFER_LIMIT = 5
    WINDOW_MINUTES = 2

    @staticmethod
    def _row_to_flag(row):
        if row is None:
            return None

        return FraudFlag(
            flag_id=row[0],
            transaction_id=row[1],
            reason=row[2],
            flagged_on=row[3],
            reviewed=row[4],
        )

    def Evaluate(self, transactionId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT TransactionID, AccountID, TransactionType,
                       TransactionDate
                FROM dbo.[Transaction]
                WHERE TransactionID = ?
                """,
                (transactionId,),
            )
            transaction = cursor.fetchone()

            if transaction is None:
                return None

            _, account_id, transaction_type, transaction_date = transaction

            if transaction_type.lower() != "transfer":
                return None

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM dbo.[Transaction]
                WHERE AccountID = ?
                  AND LOWER(TransactionType) = 'transfer'
                  AND TransactionDate >= ?
                  AND TransactionDate <= DATEADD(MINUTE, 2, ?)
                """,
                (account_id, transaction_date, transaction_date),
            )
            transfer_count = cursor.fetchone()[0]

            if transfer_count < self.RAPID_TRANSFER_LIMIT:
                return None

            reason = (
                "Five or more rapid transfers from the same account "
                "within two minutes."
            )

            cursor.execute(
                """
                SELECT FlagID
                FROM dbo.FraudFlag
                WHERE TransactionID = ?
                  AND Reason = ?
                """,
                (transactionId, reason),
            )

            if cursor.fetchone() is not None:
                raise SuspiciousActivityError(
                    "Suspicious activity detected: five or more rapid "
                    "transfers from the same account within two minutes."
                )

            cursor.execute(
                """
                INSERT INTO dbo.FraudFlag
                    (TransactionID, Reason, FlaggedOn, Reviewed)
                OUTPUT INSERTED.FlagID, INSERTED.TransactionID,
                       INSERTED.Reason, INSERTED.FlaggedOn,
                       INSERTED.Reviewed
                VALUES (?, ?, SYSDATETIME(), 0)
                """,
                (transactionId, reason),
            )

            flag = self._row_to_flag(cursor.fetchone())
            conn.commit()

            raise SuspiciousActivityError(
                "Suspicious activity detected: five or more rapid "
                "transfers from the same account within two minutes."
            )

        except SuspiciousActivityError:
            conn.commit()
            raise
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def GetUnreviewedFlags(self):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT FlagID, TransactionID, Reason, FlaggedOn, Reviewed
                FROM dbo.FraudFlag
                WHERE Reviewed = 0
                ORDER BY FlaggedOn, FlagID
                """
            )
            return [
                self._row_to_flag(row)
                for row in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def ReviewFlag(self, flagId):
        conn = DBConnection.getConnection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                UPDATE dbo.FraudFlag
                SET Reviewed = 1
                WHERE FlagID = ? AND Reviewed = 0
                """,
                (flagId,),
            )

            if cursor.rowcount == 0:
                conn.commit()
                raise ValueError(
                    f"Unreviewed fraud flag {flagId} was not found."
                )

            cursor.execute(
                """
                SELECT FlagID, TransactionID, Reason, FlaggedOn, Reviewed
                FROM dbo.FraudFlag
                WHERE FlagID = ?
                """,
                (flagId,),
            )
            flag = self._row_to_flag(cursor.fetchone())
            conn.commit()
            return flag

        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
