
from datetime import date, timedelta

from entity.customer import Customer
from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount
from entity.transaction import Transaction
from entity.transfer_transaction import TransferTransaction
from entity.card import Card
from entity.branch import Branch
from entity.fraud_flag import FraudFlag


def main():
    print("=" * 50)
    print("       BANKSPHERE DOMAIN MODEL DEMO")
    print("=" * 50)

    # 1. Create customer and accounts
    customer = Customer(
        1, "Priya", "K", "priya@example.com", "NID001"
    )

    savings = SavingsAccount(101, 1, 1000.0, 0.12)
    checking = CheckingAccount(102, 1, 1000.0, 500.0)

    customer.open_account(savings)
    customer.open_account(checking)

    print("\n1. CUSTOMER AND ACCOUNTS")
    print(f"Customer: {customer.first_name} {customer.last_name}")
    print(f"Accounts opened: {len(customer.accounts)}")

    # 2. Polymorphism: same method, different account types
    print("\n2. INHERITANCE AND POLYMORPHISM")
    for account in [savings, checking]:
        print(account.account_details())

    # 3. Deposit and withdrawal
    print("\n3. DEPOSIT AND WITHDRAWAL")
    savings.deposit(500)
    savings.withdraw(200)
    print(f"Savings balance: {savings.balance:.2f}")

    checking.withdraw(1200)
    print(f"Checking balance after overdraft: {checking.balance:.2f}")

    # 4. Savings interest
    print("\n4. MONTHLY INTEREST")
    interest = savings.apply_monthly_interest()
    print(f"Interest earned: {interest:.2f}")
    print(f"Updated savings balance: {savings.balance:.2f}")

    # 5. Transaction execution and reversal
    print("\n5. TRANSACTION")
    transaction = Transaction(
        transaction_id=1001,
        account_id=101,
        transaction_type="Deposit",
        amount=500,
        transaction_date=date.today()
    )
    print(transaction.execute())
    print(transaction.reverse())

    # 6. Transfer domain model
    print("\n6. TRANSFER")
    transfer = TransferTransaction(
        transaction_id=1002,
        account_id=101,
        amount=100,
        transaction_date=date.today(),
        related_account=checking
    )
    print(transfer.execute())
    print("Note: Actual balance movement belongs in the service layer.")

    # 7. Card authorization
    print("\n7. CARD MANAGEMENT")
    card = Card(
        1, 101, "**** **** **** 1234",
        date.today() + timedelta(days=365)
    )
    print(f"Card expired: {card.is_expired()}")
    print(f"Can authorize: {card.can_authorize_transaction()}")
    card.block()
    print(f"Can authorize after blocking: {card.can_authorize_transaction()}")

    # 8. Branch
    print("\n8. BRANCH")
    branch = Branch(1, "Chennai Main", "Chennai")
    print(f"{branch.branch_name}, {branch.city}")

    # 9. Fraud flag review
    print("\n9. FRAUD FLAG")
    flag = FraudFlag(1, 1001, "Unusual transaction")
    flag.mark_reviewed()
    print(f"Flag reviewed: {flag.reviewed}")

    # 10. Demonstrate business-rule violations
    print("\n10. BUSINESS-RULE VALIDATION")

    invalid_operations = [
        ("Negative deposit", lambda: savings.deposit(-100)),
        ("Insufficient savings balance", lambda: savings.withdraw(999999)),
        ("Invalid interest rate", lambda: SavingsAccount(
            103, 1, 1000, 1.5
        )),
        ("Non-positive transaction amount", lambda: Transaction(amount=0)),
        ("Reviewing a flag twice", flag.mark_reviewed),
    ]

    for description, operation in invalid_operations:
        try:
            operation()
            print(f"UNEXPECTED: {description} was accepted.")
        except ValueError as error:
            print(f"Rejected correctly: {description} — {error}")

    print("\n" + "=" * 50)
    print("       DOMAIN DEMO COMPLETED")
    print("=" * 50)


if __name__ == "__main__":
    main()
