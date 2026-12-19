# BankSphere - Banking Management System

## Project Overview

BankSphere is a Python-based banking management system developed as an educational case study using Microsoft SQL Server. It demonstrates database design, object-oriented programming, service-layer implementation, business-rule validation, automated testing, and Agile development practices.

The project is organized into four development sprints, following the BankSphere case study requirements.

## Objectives

- Manage customer information and bank accounts.
- Model savings and checking accounts.
- Support deposits, withdrawals, and fund transfers.
- Represent transactions, cards, branches, and fraud flags.
- Apply domain validation and banking business rules.
- Integrate Python services with Microsoft SQL Server.
- Demonstrate sprint planning, testing, version control, and documentation.

## Technology Stack

- **Language:** Python 3.13
- **Database:** Microsoft SQL Server
- **Database Name:** BankSphereDB
- **Database Connectivity:** pyodbc
- **Testing:** pytest
- **Version Control:** Git and GitHub
- **Development Environment:** Visual Studio Code

## Project Structure

```text
BankSphere/
|-- dao/
|   |-- customer_service.py
|   |-- account_service.py
|   |-- transaction_service.py
|   |-- card_service.py
|   |-- fraud_detection_service.py
|   |-- service_interfaces.py
|   |-- database_customer_service.py
|   |-- database_account_service.py
|   `-- database_transaction_service.py
|-- entity/
|   |-- customer.py
|   |-- account.py
|   |-- savings_account.py
|   |-- checking_account.py
|   |-- transaction.py
|   |-- transfer_transaction.py
|   |-- card.py
|   |-- branch.py
|   `-- fraud_flag.py
|-- exception/
|   `-- custom_exceptions.py
|-- main/
|   `-- domain_demo.py
|-- report/
|   `-- report_generator.py
|-- util/
|   |-- db_connection.py
|   |-- database_context.py
|   `-- property_util.py
|-- schema.sql
|-- sample_data.sql
|-- settings.properties.example
|-- test_entities.py
|-- test_customer_service.py
|-- test_account_service.py
|-- test_transaction_service.py
|-- test_report_generator.py
|-- test_database_transaction_service.py
|-- README.md
`-- .gitignore
```

This structure highlights the main project components. Additional test files and modules may be present as development continues.

## Database

The SQL Server database is named `BankSphereDB`. Its schema includes six core tables:

1. Customer
2. Account
3. Transaction
4. Branch
5. Card
6. FraudFlag

The Python database layer uses parameterized SQL queries through `pyodbc`. Database-backed customer, account, and transaction services have been implemented.

## Setup and Configuration

### Prerequisites

- Python 3.13
- Microsoft SQL Server
- SQL Server Management Studio (SSMS), for database management
- An installed Microsoft ODBC driver supported by `pyodbc`
- Git

### 1. Clone the repository

```powershell
git clone https://github.com/Priya-2909/BankSphere.git
cd BankSphere
```

### 2. Install dependencies

```powershell
python -m pip install pyodbc pytest
```

### 3. Configure the database connection

Create your local configuration file from the example:

```powershell
Copy-Item settings.properties.example settings.properties
```

Edit `settings.properties` to match your local SQL Server configuration.

Example for a local SQL Server using Windows Authentication:

```properties
hostname=localhost
database=BankSphereDB
username=
password=
port=1434
```

The connection utility uses Windows Authentication for this configuration. The actual server and port must match your local SQL Server setup. The example port is not necessarily the port used by your SQL Server instance.

### 4. Create and populate the database

Use SQL Server Management Studio to create or select `BankSphereDB`, then execute `schema.sql` and `sample_data.sql` in the appropriate order.

**Caution:** Review the SQL scripts before running them against a database containing data you want to preserve.

### 5. Run the domain demonstration

From the project root:

```powershell
python -m main.domain_demo
```

## Running Tests

Run the complete test suite:

```powershell
python -m pytest -q
```

Run the entity tests:

```powershell
python -m pytest test_entities.py -v
```

Run the database transaction service tests:

```powershell
python -m pytest test_database_transaction_service.py -v
```

The latest recorded full-suite result during development was **81 passed**. Run the tests again after making changes to confirm the current result.

The database transaction tests use SQL Server and require a working database connection.

## Project Progress

### Sprint 1 - Database Design

- [x] Create and commit the database schema.
- [x] Create the Git repository and Sprint 1 tag.
- [ ] Verify all remaining Sprint 1 deliverables against the case study checklist.

### Sprint 2 - Domain Model

- [x] Implement nine domain entity classes.
- [x] Implement savings and checking account inheritance.
- [x] Add domain validation and business-rule methods.
- [x] Create a domain demonstration.
- [x] Pass the entity test suite.
- [x] Commit and tag Sprint 2.

### Sprint 3 - Service Layer

- [x] Implement service interfaces.
- [x] Implement custom exceptions.
- [x] Implement in-memory customer, account, transaction, card, and fraud-detection services.
- [x] Implement report generation.
- [x] Add service and report tests.
- [x] Commit and tag Sprint 3.

### Sprint 4 - Database Integration and Validation

- [x] Implement SQL Server connection utilities.
- [x] Implement shared database query utilities.
- [x] Implement database-backed customer service.
- [x] Implement database-backed account service.
- [x] Implement database-backed transaction service.
- [x] Add database transaction integration tests.
- [x] Commit and push the database service implementation.
- [ ] Verify and complete the remaining Sprint 4 requirements from the case study.
- [ ] Finalize the console application and documentation as required by the case study.

## Version Control

Repository: https://github.com/Priya-2909/BankSphere

Sprint tags:

- `sprint-1`
- `sprint-2`
- `sprint-3`

The latest database-service commit is `bbd64d3`.

## Author

Priya S

## License

This project is developed for educational and case-study purposes.
