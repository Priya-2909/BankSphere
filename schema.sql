
-- BankSphere Database Schema
-- Sprint 1 - T-3: SQL Server DDL Scripts

USE BankSphereDB;
GO

-- 1. Customer table
CREATE TABLE Customer (
    CustomerID INT IDENTITY(1,1) PRIMARY KEY,
    FirstName NVARCHAR(50),
    LastName NVARCHAR(50),
    Email NVARCHAR(100) UNIQUE,
    NationalID NVARCHAR(30) UNIQUE
);
GO

-- 2. Account table
CREATE TABLE Account (
    AccountID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    AccountType NVARCHAR(20),
    Balance DECIMAL(15,2) CHECK (Balance >= 0),
    OpenedDate DATE,
    Status NVARCHAR(20) DEFAULT 'Active',
    FOREIGN KEY (CustomerID)
        REFERENCES Customer(CustomerID)
);
GO

-- 3. Transaction table
CREATE TABLE [Transaction] (
    TransactionID INT IDENTITY(1,1) PRIMARY KEY,
    AccountID INT NOT NULL,
    TransactionType NVARCHAR(20),
    Amount DECIMAL(15,2) CHECK (Amount > 0),
    TransactionDate DATETIME2,
    RelatedAccountID INT,
    FOREIGN KEY (AccountID)
        REFERENCES Account(AccountID)
);
GO

-- 4. Branch table
CREATE TABLE Branch (
    BranchID INT IDENTITY(1,1) PRIMARY KEY,
    BranchName NVARCHAR(100),
    City NVARCHAR(50)
);
GO

-- 5. Card table
CREATE TABLE Card (
    CardID INT IDENTITY(1,1) PRIMARY KEY,
    AccountID INT NOT NULL,
    CardNumberMasked NVARCHAR(20),
    ExpiryDate DATE,
    Status NVARCHAR(20),
    FOREIGN KEY (AccountID)
        REFERENCES Account(AccountID)
);
GO

-- 6. FraudFlag table
CREATE TABLE FraudFlag (
    FlagID INT IDENTITY(1,1) PRIMARY KEY,
    TransactionID INT NOT NULL,
    Reason NVARCHAR(200),
    FlaggedOn DATETIME2,
    Reviewed BIT DEFAULT 0,
    FOREIGN KEY (TransactionID)
        REFERENCES [Transaction](TransactionID)
);
GO
