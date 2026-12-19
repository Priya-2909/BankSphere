from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from dao.database_customer_service import DatabaseCustomerService
from dao.database_account_service import DatabaseAccountService
from dao.database_transaction_service import DatabaseTransactionService
from dao.database_card_service import DatabaseCardService
from dao.database_fraud_detection_service import DatabaseFraudDetectionService
from report.database_report_generator import DatabaseReportGenerator
from util.database_context import DatabaseContext
from entity.customer import Customer
from entity.savings_account import SavingsAccount
from entity.checking_account import CheckingAccount


class MainModule:
    """Menu-driven entry point for BankSphere."""

    def __init__(self):
        self.customer_service = DatabaseCustomerService()
        self.account_service = DatabaseAccountService()
        self.transaction_service = DatabaseTransactionService()
        self.card_service = DatabaseCardService()
        self.fraud_service = DatabaseFraudDetectionService()
        self.reports = DatabaseReportGenerator()

    @staticmethod
    def read_int(prompt):
        while True:
            try:
                value = int(input(prompt).strip())
                if value <= 0:
                    print("Enter a positive number.")
                    continue
                return value
            except ValueError:
                print("Enter a valid whole number.")

    @staticmethod
    def read_amount(prompt):
        while True:
            try:
                amount = Decimal(input(prompt).strip())
                if not amount.is_finite() or amount <= 0:
                    print("Amount must be a positive number.")
                    continue
                return amount
            except (InvalidOperation, ValueError):
                print("Enter a valid amount, for example 250.00.")

    @staticmethod
    def read_text(prompt):
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print("This field cannot be empty.")

    @staticmethod
    def read_date(prompt):
        while True:
            try:
                return date.fromisoformat(input(prompt + " (YYYY-MM-DD): ").strip())
            except ValueError:
                print("Enter a valid date in YYYY-MM-DD format.")

    @staticmethod
    def show_result(result):
        if result is None:
            print("Operation completed. No record returned.")
        elif isinstance(result, (list, tuple)) and not result:
            print("No records found.")
        else:
            print(result)

    @staticmethod
    def run_operation(operation):
        try:
            result = operation()
            MainModule.show_result(result)
        except Exception as exc:
            print(f"Operation failed: {exc}")

    def customer_menu(self):
        while True:
            print("\n--- Customer Operations ---")
            print("1. Get customer by ID")
            print("2. Get customer by National ID")
            print("3. Register customer")
            print("4. Update customer")
            print("5. Delete customer")
            print("0. Back")
            choice = input("Choose an operation: ").strip()

            if choice == "0":
                return
            elif choice == "1":
                self.run_operation(lambda: self.customer_service.GetCustomerById(
                    self.read_int("Customer ID: ")))
            elif choice == "2":
                self.run_operation(lambda: self.customer_service.GetCustomerByNationalId(
                    self.read_text("National ID: ")))
            elif choice in ("3", "4"):
                customer_id = (
                    self.read_int("Customer ID: ") if choice == "4" else None
                )
                customer = Customer(
                    customer_id=customer_id,
                    first_name=self.read_text("First name: "),
                    last_name=self.read_text("Last name: "),
                    email=self.read_text("Email: "),
                    national_id=self.read_text("National ID: "),
                )
                if choice == "3":
                    self.run_operation(lambda: self.customer_service.RegisterCustomer(customer))
                else:
                    self.run_operation(lambda: self.customer_service.UpdateCustomer(customer))
            elif choice == "5":
                customer_id = self.read_int("Customer ID to delete: ")
                self.run_operation(lambda: self.customer_service.DeleteCustomer(customer_id))
            else:
                print("Invalid choice.")

    def account_menu(self):
        while True:
            print("\n--- Account Operations ---")
            print("1. Get account by ID")
            print("2. Get accounts by customer ID")
            print("3. Open savings account")
            print("4. Open checking account")
            print("5. Update account")
            print("6. Close account")
            print("0. Back")
            choice = input("Choose an operation: ").strip()

            if choice == "0":
                return
            elif choice == "1":
                self.run_operation(lambda: self.account_service.GetAccountById(
                    self.read_int("Account ID: ")))
            elif choice == "2":
                self.run_operation(lambda: self.account_service.GetAccountsByCustomerId(
                    self.read_int("Customer ID: ")))
            elif choice in ("3", "4"):
                customer_id = self.read_int("Customer ID: ")
                balance = self.read_amount("Opening balance: ")
                if choice == "3":
                    account = SavingsAccount(customer_id=customer_id, balance=balance)
                else:
                    overdraft = Decimal(input("Overdraft limit: ").strip())
                    if overdraft < 0:
                        print("Overdraft cannot be negative.")
                        continue
                    account = CheckingAccount(
                        customer_id=customer_id,
                        balance=balance,
                        overdraft_limit=overdraft,
                    )
                self.run_operation(lambda: self.account_service.OpenAccount(account))
            elif choice == "5":
                account_id = self.read_int("Account ID: ")
                existing = self.account_service.GetAccountById(account_id)
                if existing is None:
                    print("Account not found.")
                    continue
                balance = self.read_amount("New balance: ")
                status = self.read_text("Status (Active/Frozen/Closed): ")
                if status not in ("Active", "Frozen", "Closed"):
                    print("Invalid status.")
                    continue

                # Rebuild the entity because Account.balance has no setter.
                if isinstance(existing, SavingsAccount):
                    updated = SavingsAccount(
                        account_id=existing.account_id,
                        customer_id=existing.customer_id,
                        balance=balance,
                        interest_rate=getattr(existing, "interest_rate", 0.03),
                        opened_date=existing.opened_date,
                        status=status,
                    )
                elif isinstance(existing, CheckingAccount):
                    updated = CheckingAccount(
                        account_id=existing.account_id,
                        customer_id=existing.customer_id,
                        balance=balance,
                        overdraft_limit=getattr(existing, "overdraft_limit", 0),
                        opened_date=existing.opened_date,
                        status=status,
                    )
                else:
                    print("Unsupported account type.")
                    continue
                self.run_operation(lambda: self.account_service.UpdateAccount(updated))
            elif choice == "6":
                account_id = self.read_int("Account ID to close: ")
                self.run_operation(lambda: self.account_service.CloseAccount(account_id))
            else:
                print("Invalid choice.")

    def transaction_menu(self):
        while True:
            print("\n--- Transaction Operations ---")
            print("1. Deposit")
            print("2. Withdraw")
            print("3. Transfer")
            print("4. Account statement")
            print("0. Back")
            choice = input("Choose an operation: ").strip()

            if choice == "0":
                return
            elif choice in ("1", "2"):
                account_id = self.read_int("Account ID: ")
                amount = self.read_amount("Amount: ")
                if choice == "1":
                    self.run_operation(lambda: self.transaction_service.Deposit(account_id, amount))
                else:
                    self.run_operation(lambda: self.transaction_service.Withdraw(account_id, amount))
            elif choice == "3":
                source = self.read_int("Source account ID: ")
                destination = self.read_int("Destination account ID: ")
                amount = self.read_amount("Transfer amount: ")
                self.run_operation(lambda: self.transaction_service.Transfer(source, destination, amount))
            elif choice == "4":
                account_id = self.read_int("Account ID: ")
                start = self.read_date("Start date")
                end = self.read_date("End date")
                if start > end:
                    print("Start date must not be after end date.")
                    continue
                self.run_operation(lambda: self.transaction_service.GetStatement(account_id, start, end))
            else:
                print("Invalid choice.")

    def card_menu(self):
        while True:
            print("\n--- Card Operations ---")
            print("1. Get cards by account ID")
            print("2. Issue card")
            print("3. Block card")
            print("4. Authorize payment")
            print("0. Back")
            choice = input("Choose an operation: ").strip()

            if choice == "0":
                return
            elif choice == "1":
                account_id = self.read_int("Account ID: ")
                self.run_operation(lambda: self.card_service.GetCardsByAccountId(account_id))
            elif choice == "2":
                account_id = self.read_int("Account ID: ")
                self.run_operation(lambda: self.card_service.IssueCard(account_id))
            elif choice == "3":
                card_id = self.read_int("Card ID: ")
                self.run_operation(lambda: self.card_service.BlockCard(card_id))
            elif choice == "4":
                card_id = self.read_int("Card ID: ")
                amount = self.read_amount("Payment amount: ")
                self.run_operation(lambda: self.card_service.Authorize(card_id, amount))
            else:
                print("Invalid choice.")

    def fraud_menu(self):
        while True:
            print("\n--- Fraud Detection ---")
            print("1. Evaluate transaction")
            print("2. Get unreviewed flags")
            print("3. Review flag")
            print("0. Back")
            choice = input("Choose an operation: ").strip()

            if choice == "0":
                return
            elif choice == "1":
                transaction_id = self.read_int("Transaction ID: ")
                self.run_operation(lambda: self.fraud_service.Evaluate(transaction_id))
            elif choice == "2":
                self.run_operation(self.fraud_service.GetUnreviewedFlags)
            elif choice == "3":
                flag_id = self.read_int("Fraud flag ID: ")
                self.run_operation(lambda: self.fraud_service.ReviewFlag(flag_id))
            else:
                print("Invalid choice.")

    def database_menu(self):
        print("\n--- Database Context ---")
        print("1. Test database connection (read-only)")
        print("0. Back")
        choice = input("Choose an operation: ").strip()

        if choice == "1":
            try:
                row = DatabaseContext.fetch_one("SELECT 1")
                print("Database connection successful:", row)
            except Exception as exc:
                print(f"Database check failed: {exc}")
        elif choice != "0":
            print("Invalid choice.")

    def report_menu(self):
        while True:
            print("\n--- Report Generator ---")
            print("1. Account statement")
            print("2. Monthly transaction volume")
            print("3. Top spending customers")
            print("4. Unreviewed fraud flags")
            print("0. Back")
            choice = input("Choose a report: ").strip()

            if choice == "0":
                return
            elif choice == "1":
                account_id = self.read_int("Account ID: ")
                start = self.read_date("Start date")
                end = self.read_date("End date")
                if start > end:
                    print("Start date must not be after end date.")
                    continue
                self.run_operation(lambda: self.reports.get_account_statement(account_id, start, end))
            elif choice == "2":
                self.run_operation(self.reports.get_monthly_transaction_volume)
            elif choice == "3":
                limit = self.read_int("Number of customers to show: ")
                self.run_operation(lambda: self.reports.get_top_spending_customers(limit))
            elif choice == "4":
                self.run_operation(self.reports.get_unreviewed_fraud_flags)
            else:
                print("Invalid choice.")

    def domain_menu(self):
        while True:
            print("\n--- Domain Operations ---")
            print("1. View account domain details")
            print("2. Execute a sample transaction")
            print("3. Reverse a sample transaction")
            print("0. Back")
            choice = input("Choose an operation: ").strip()

            if choice == "0":
                return
            elif choice == "1":
                account_id = self.read_int("Account ID: ")
                account = self.account_service.GetAccountById(account_id)
                if account is None:
                    print("Account not found.")
                else:
                    print(account.account_details())
            elif choice in ("2", "3"):
                from entity.transaction import Transaction

                transaction = Transaction(
                    transaction_type="Domain Demo",
                    amount=self.read_amount("Sample amount: "),
                )
                if choice == "2":
                    print(transaction.execute())
                else:
                    transaction.execute()
                    print(transaction.reverse())
            else:
                print("Invalid choice.")


    def main(self):
        menus = {
            "1": self.customer_menu,
            "2": self.account_menu,
            "3": self.transaction_menu,
            "4": self.card_menu,
            "5": self.fraud_menu,
            "6": self.database_menu,
            "7": self.report_menu,
            "8": self.domain_menu,
        }

        while True:
            print("\n================================")
            print("       BANKSPHERE MENU")
            print("================================")
            print("1. Customer Operations")
            print("2. Account Operations")
            print("3. Transaction Operations")
            print("4. Card Operations")
            print("5. Fraud Detection Operations")
            print("6. Database Context Operations")
            print("7. Report Generator Operations")
            print("8. Domain Operations")
            print("0. Exit")
            print("================================")

            choice = input("Enter your choice: ").strip()

            if choice == "0":
                print("Exiting BankSphere. Goodbye!")
                break

            menu_action = menus.get(choice)

            if menu_action:
                try:
                    menu_action()
                except Exception as exc:
                    print(f"Unable to open this menu: {exc}")
            else:
                print("Invalid choice. Please enter a number from 0 to 8.")


if __name__ == "__main__":
    try:
        MainModule().main()
    except KeyboardInterrupt:
        print("\nBankSphere stopped safely.")
