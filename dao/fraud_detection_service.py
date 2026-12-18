
from datetime import timedelta

from dao.service_interfaces import IFraudDetectionService
from entity.fraud_flag import FraudFlag
from exception.custom_exceptions import SuspiciousActivityError


class FraudDetectionService(IFraudDetectionService):
    """Detect suspicious transaction patterns using in-memory collections."""

    def __init__(self, transactions=None, fraud_flags=None):
        self.transactions = list(transactions) if transactions is not None else []
        self.fraud_flags = list(fraud_flags) if fraud_flags is not None else []

    def Evaluate(self, transactionId):
        transaction = next(
            (
                t for t in self.transactions
                if t.transaction_id == transactionId
            ),
            None,
        )

        if transaction is None:
            return None

        if transaction.transaction_type.lower() != "transfer":
            return None

        # Find transfers from the same account.
        matching_transfers = [
            t for t in self.transactions
            if t.account_id == transaction.account_id
            and t.transaction_type.lower() == "transfer"
        ]

        # Sort transfers chronologically to evaluate rolling
        # two-minute windows.
        matching_transfers.sort(key=lambda t: t.transaction_date)

        suspicious_pattern_found = False

        for index, start_transfer in enumerate(matching_transfers):
            window_end = start_transfer.transaction_date + timedelta(minutes=2)

            transfers_in_window = [
                t for t in matching_transfers[index:]
                if t.transaction_date <= window_end
            ]

            if len(transfers_in_window) >= 5:
                suspicious_pattern_found = True
                break

        if not suspicious_pattern_found:
            return None

        # Check whether this transaction already has a rapid-transfer flag.
        existing_flag = next(
            (
                flag for flag in self.fraud_flags
                if flag.transaction_id == transactionId
                and "rapid transfers" in flag.reason.lower()
            ),
            None,
        )

        if existing_flag is not None:
            raise SuspiciousActivityError(
                "Suspicious activity detected: five or more rapid "
                "transfers from the same account within two minutes."
            )

        # Create a flag for manual review.
        flag = FraudFlag(
            flag_id=max(
                (f.flag_id or 0 for f in self.fraud_flags),
                default=0,
            ) + 1,
            transaction_id=transactionId,
            reason=(
                "Five or more rapid transfers from the same account "
                "within two minutes."
            ),
        )

        self.fraud_flags.append(flag)

        raise SuspiciousActivityError(
            "Suspicious activity detected: five or more rapid "
            "transfers from the same account within two minutes."
        )

    def GetUnreviewedFlags(self):
        return [
            flag for flag in self.fraud_flags
            if not flag.reviewed
        ]

    def ReviewFlag(self, flagId):
        flag = next(
            (f for f in self.fraud_flags if f.flag_id == flagId),
            None,
        )

        if flag is None:
            raise ValueError(f"Fraud flag {flagId} was not found.")

        flag.mark_reviewed()
        return flag
