# BankSphere – Banking Management System

## Project Overview

BankSphere is a menu-driven, console-based banking application developed using Python and Microsoft SQL Server. It is designed to manage banking operations while demonstrating object-oriented programming, database management, exception handling, and software testing.

## Objectives

- Manage customer information.
- Maintain bank accounts and account details.
- Support deposits, withdrawals, and fund transfers.
- Manage bank cards.
- Identify and track potentially fraudulent transactions.
- Generate banking reports.
- Maintain data integrity through database constraints.

## Technology Stack

- **Programming Language:** Python 3.13
- **Database:** Microsoft SQL Server
- **Database Connectivity:** pyodbc
- **Development Environment:** Visual Studio Code
- **Version Control:** Git and GitHub
- **Testing:** Python unit testing

## Project Structure

```text
BankSphere/
├── entity/       # Banking entity classes
├── dao/          # Database access operations
├── exception/    # Custom exception classes
├── util/         # Shared utilities and configuration
├── main/         # Application entry point and menu
├── tests/        # Unit tests
├── README.md     # Project documentation
└── .gitignore    # Files excluded from Git
```

## Database

The project uses a database named `BankSphereDB` with the following six tables:

1. Customer
2. Account
3. Transaction
4. Branch
5. Card
6. FraudFlag

The database design includes primary keys, foreign keys, unique constraints, and validation rules to maintain data integrity.

## Project Progress

**Current Phase:** Sprint 1 – Database Design and Setup

Planned activities:

- [x] Initialize the Git repository and project structure.
- [ ] Design the entity-relationship diagram.
- [ ] Create database tables and constraints.
- [ ] Insert sample data.
- [ ] Verify database constraints.
- [ ] Review Sprint 1 and create the sprint tag.

## How to Run

The application setup and execution instructions will be added as development progresses.

## Author

Priya S

## License

This project is developed for educational and case-study purposes.
