# BankSphere - Banking Management System

## Project Overview

BankSphere is an educational banking management system built with Python and Microsoft SQL Server. It demonstrates database design, object-oriented programming, service-layer architecture, banking business rules, Agile development, and automated testing.

## Technology Stack

- Python 3.13
- Microsoft SQL Server
- Database: `BankSphereDB`
- pyodbc
- pytest
- Git and GitHub
- Visual Studio Code

## Features

- Customer registration, lookup, update, and deletion
- Savings and checking account management
- Deposits, withdrawals, transfers, and account statements
- Card lookup, issuance, blocking, and authorization
- Fraud evaluation and fraud-flag review
- Shared database query utilities
- Account statement and transaction reports
- Monthly transaction volume
- Top spending customers
- Unreviewed fraud-flag reports
- Menu-driven console interface
- Domain model demonstration
- Input validation and exception handling

## Project Structure

```text
BankSphere/
├── dao/
│   ├── customer_service.py
│   ├── account_service.py
│   ├── transaction_service.py
│   ├── card_service.py
│   ├── fraud_detection_service.py
│   ├── service_interfaces.py
│   ├── database_customer_service.py
│   ├── database_account_service.py
│   ├── database_transaction_service.py
│   ├── database_card_service.py
│   └── database_fraud_detection_service.py
├── entity/
├── exception/
├── main/
│   ├── main_module.py
│   └── domain_demo.py
├── report/
│   ├── report_generator.py
│   └── database_report_generator.py
├── util/
│   ├── db_connection.py
│   ├── database_context.py
│   └── property_util.py
├── schema.sql
├── sample_data.sql
├── ER Diagram.pdf
├── settings.properties.example
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.13
- Microsoft SQL Server
- SQL Server Management Studio (SSMS)
- A compatible Microsoft ODBC driver
- Git

## Setup

### 1. Clone the repository

```powershell
git clone https://github.com/Priya-2909/BankSphere.git
cd BankSphere
```

### 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Configure the database connection

Create a local configuration file:

```powershell
Copy-Item settings.properties.example settings.properties
```

Edit `settings.properties` to match your SQL Server instance and authentication settings. Do not commit credentials or other secrets.

### 4. Prepare the database

In SQL Server Management Studio, select or create `BankSphereDB`. Review `schema.sql` and `sample_data.sql`, then execute them in the appropriate order.

**Warning:** Review the scripts before running them against a database containing data you want to preserve. The sample-data script is intended for a freshly prepared database and should not be rerun against an already populated database.

## Running the Application

From the project root:

```powershell
python -m main.main_module
```

The main menu provides:

1. Customer Operations
2. Account Operations
3. Transaction Operations
4. Card Operations
5. Fraud Detection Operations
6. Database Context Operations
7. Report Generator Operations
8. Domain Operations
0. Exit

Use `0` inside a submenu to return to the main menu. Use `0` at the main menu to exit.

To run the domain demonstration:

```powershell
python -m main.domain_demo
```

## Running Tests

Run the full test suite:

```powershell
python -m pytest -q
```

Run an individual test module:

```powershell
python -m pytest test_entities.py -v
```

## Current Verification Status

The latest recorded automated test run completed successfully with **129 tests passed**.

Python compilation of `main/main_module.py` also completed successfully.

These checks confirm that the current test suite passes and the main module has valid Python syntax. They do not independently confirm that every case-study requirement or every database-backed operation has been fully validated.

## Agile Development

The project follows a four-sprint case-study structure.

### Sprint 1 - Database Design
- Database schema and SQL Server setup
- Schema version control and documentation

### Sprint 2 - Domain Model
- Customer and account entities
- Savings and checking account inheritance
- Transaction, card, branch, and fraud-flag models
- Domain validation and unit tests

### Sprint 3 - Service Layer
- Service interfaces and implementations
- In-memory banking services
- Report generation and automated tests

### Sprint 4 - Database Integration
- SQL Server connection and query utilities
- Database-backed customer and account services
- Database-backed transaction, card, and fraud services
- Database-backed reports
- Console menu integration
- Testing, exception handling, and documentation

Verify sprint completion against the official case-study checklist before submission.

## Version Control

Repository: https://github.com/Priya-2909/BankSphere

Known sprint tags:
- `sprint-1`
- `sprint-2`
- `sprint-3`

## Author

Priya S

## Purpose

Educational project developed for a banking-system case study.
