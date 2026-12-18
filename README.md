# BankSphere – Banking Management System

## Project Overview

BankSphere is a Python-based banking management system case study using Microsoft SQL Server. The project demonstrates database design, object-oriented programming, business-rule validation, Agile methodology, and software testing.

Development is organized into four sprints, following the requirements defined in the BankSphere case study.

## Objectives

- Manage customer information and bank accounts.
- Model savings and checking accounts.
- Support deposits, withdrawals, and fund-transfer workflows.
- Represent cards, branches, transactions, and fraud flags.
- Enforce domain validation and banking business rules.
- Integrate database access and services in later development stages.
- Demonstrate sprint planning, implementation, testing, and version control.

## Technology Stack

- **Programming Language:** Python 3.13
- **Database:** Microsoft SQL Server
- **Database Name:** BankSphereDB
- **Database Connectivity:** pyodbc (planned for database integration)
- **Development Environment:** Visual Studio Code
- **Version Control:** Git and GitHub
- **Testing:** pytest

## Project Structure

```text
BankSphere/
├── entity/                 # Banking domain entity classes
├── dao/                    # Data access layer
├── exception/              # Custom exception classes
├── util/                   # Shared utilities and configuration
├── main/                   # Application entry points and demos
│   └── domain_demo.py      # Sprint 2 domain model demonstration
├── tests/                  # Test package
├── test_entities.py        # Entity and business-rule tests
├── schema.sql              # Database schema
├── sample_data.sql         # Sample database data
├── README.md               # Project documentation
└── .gitignore              # Git ignore rules
```

## Database

The database is named `BankSphereDB` and is designed around six core tables:

1. Customer
2. Account
3. Transaction
4. Branch
5. Card
6. FraudFlag

The schema defines relational structures and database constraints. Database connectivity and integration will be implemented in the relevant development sprint.

## Project Progress

### Sprint 1 – Database Design and Setup

- [x] Initialize the Git repository and project structure.
- [x] Create the database schema.
- [x] Commit and tag the Sprint 1 work.
- [ ] Complete any remaining Sprint 1 deliverables required by the case study.

### Sprint 2 – Domain Model

- [x] Create the nine domain entity classes.
- [x] Implement the account inheritance hierarchy.
- [x] Add constructors, properties, and domain validation.
- [x] Implement core business-rule methods.
- [x] Create the console domain demonstration.
- [x] Run entity tests: **34 passed**.
- [x] Commit and tag Sprint 2.

### Sprint 3 – Service Layer

Planned work includes service interfaces, custom exceptions, and service-level workflows, following the case study requirements.

### Sprint 4 – Database Integration and Final Validation

Planned work includes database access implementations, integration, testing, and final documentation.

## How to Run

Run the domain model demonstration from the project root:

```powershell
python -m main.domain_demo
```

Run the entity tests:

```powershell
python -m pytest test_entities.py -v
```

## Version Control

The project uses Git and GitHub. Sprint tags currently include:

- `sprint-1`
- `sprint-2`

## Author

Priya S

## License

This project is developed for educational and case-study purposes.
