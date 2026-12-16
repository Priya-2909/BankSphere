
-- BankSphere Sample Data
-- Sprint 1 - T-4
-- Run only after schema.sql on a fresh BankSphereDB.
-- Do not rerun against the database already populated.

USE BankSphereDB;
GO

-- 1. Customer: 10 rows
INSERT INTO Customer (FirstName, LastName, Email, NationalID)
VALUES
('Arun','Kumar','arun1@example.com','BS1001'),
('Priya','Sharma','priya2@example.com','BS1002'),
('Rahul','Verma','rahul3@example.com','BS1003'),
('Anita','Rajan','anita4@example.com','BS1004'),
('Karthik','Rao','karthik5@example.com','BS1005'),
('Meena','Devi','meena6@example.com','BS1006'),
('Vikram','Singh','vikram7@example.com','BS1007'),
('Divya','Kumar','divya8@example.com','BS1008'),
('Sanjay','Das','sanjay9@example.com','BS1009'),
('Kavya','Nair','kavya10@example.com','BS1010');
GO

-- 2. Account: 10 rows
INSERT INTO Account (CustomerID, AccountType, Balance, OpenedDate, Status)
VALUES
(1,'Savings',15000,'2026-01-10','Active'),
(2,'Checking',22000,'2026-01-15','Active'),
(3,'Savings',8500,'2026-02-01','Active'),
(4,'Checking',12000,'2026-02-10','Active'),
(5,'Savings',30000,'2026-02-15','Active'),
(6,'Checking',9500,'2026-03-01','Active'),
(7,'Savings',18000,'2026-03-05','Active'),
(8,'Checking',27000,'2026-03-12','Active'),
(9,'Savings',11000,'2026-03-20','Active'),
(10,'Checking',40000,'2026-04-01','Active');
GO

-- 3. Transaction: 10 rows
INSERT INTO [Transaction]
(AccountID, TransactionType, Amount, TransactionDate, RelatedAccountID)
VALUES
(1,'Deposit',2000,'2026-04-01 09:00:00',NULL),
(2,'Withdrawal',500,'2026-04-02 10:00:00',NULL),
(3,'Deposit',1500,'2026-04-03 11:00:00',NULL),
(4,'Transfer',800,'2026-04-04 12:00:00',5),
(5,'Deposit',3000,'2026-04-05 13:00:00',NULL),
(6,'Withdrawal',400,'2026-04-06 14:00:00',NULL),
(7,'Transfer',1200,'2026-04-07 15:00:00',8),
(8,'Deposit',2500,'2026-04-08 16:00:00',NULL),
(9,'Withdrawal',600,'2026-04-09 17:00:00',NULL),
(10,'Deposit',5000,'2026-04-10 18:00:00',NULL);
GO

-- 4. Branch: 10 rows
INSERT INTO Branch (BranchName, City)
VALUES
('Central Branch','Chennai'),
('North Branch','Chennai'),
('South Branch','Chennai'),
('Anna Nagar Branch','Chennai'),
('T Nagar Branch','Chennai'),
('Bangalore Main Branch','Bangalore'),
('Mumbai Central Branch','Mumbai'),
('Hyderabad Branch','Hyderabad'),
('Coimbatore Branch','Coimbatore'),
('Madurai Branch','Madurai');
GO

-- 5. Card: 10 rows
INSERT INTO Card (AccountID, CardNumberMasked, ExpiryDate, Status)
VALUES
(1,'**** **** **** 1001','2028-12-31','Active'),
(2,'**** **** **** 1002','2028-11-30','Active'),
(3,'**** **** **** 1003','2029-01-31','Active'),
(4,'**** **** **** 1004','2028-10-31','Blocked'),
(5,'**** **** **** 1005','2029-03-31','Active'),
(6,'**** **** **** 1006','2028-09-30','Active'),
(7,'**** **** **** 1007','2029-05-31','Expired'),
(8,'**** **** **** 1008','2028-08-31','Active'),
(9,'**** **** **** 1009','2029-07-31','Active'),
(10,'**** **** **** 1010','2029-06-30','Active');
GO

-- 6. FraudFlag: 10 rows
INSERT INTO FraudFlag (TransactionID, Reason, FlaggedOn, Reviewed)
VALUES
(1,'Unusual transaction amount','2026-04-11 09:00:00',0),
(2,'Suspicious withdrawal pattern','2026-04-11 09:10:00',0),
(3,'Repeated transaction activity','2026-04-11 09:20:00',1),
(4,'Potential suspicious transfer','2026-04-11 09:30:00',0),
(5,'Transaction requires review','2026-04-11 09:40:00',1),
(6,'Unusual withdrawal activity','2026-04-11 09:50:00',0),
(7,'Potential rapid transfer pattern','2026-04-11 10:00:00',0),
(8,'Transaction flagged for review','2026-04-11 10:10:00',1),
(9,'Unusual spending pattern','2026-04-11 10:20:00',0),
(10,'Suspicious activity detected','2026-04-11 10:30:00',0);
GO
