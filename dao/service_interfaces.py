
from abc import ABC, abstractmethod


class ICustomerService(ABC):
    @abstractmethod
    def GetCustomerById(self, customerId):
        pass

    @abstractmethod
    def GetCustomerByNationalId(self, nationalId):
        pass

    @abstractmethod
    def RegisterCustomer(self, customerData):
        pass

    @abstractmethod
    def UpdateCustomer(self, customerData):
        pass

    @abstractmethod
    def DeleteCustomer(self, customerId):
        pass


class IAccountService(ABC):
    @abstractmethod
    def GetAccountById(self, accountId):
        pass

    @abstractmethod
    def GetAccountsByCustomerId(self, customerId):
        pass

    @abstractmethod
    def OpenAccount(self, accountData):
        pass

    @abstractmethod
    def UpdateAccount(self, accountData):
        pass

    @abstractmethod
    def CloseAccount(self, accountId):
        pass


class ITransactionService(ABC):
    @abstractmethod
    def Deposit(self, accountId, amount):
        pass

    @abstractmethod
    def Withdraw(self, accountId, amount):
        pass

    @abstractmethod
    def Transfer(self, fromAccountId, toAccountId, amount):
        pass

    @abstractmethod
    def GetStatement(self, accountId, fromDate, toDate):
        pass


class ICardService(ABC):
    @abstractmethod
    def GetCardsByAccountId(self, accountId):
        pass

    @abstractmethod
    def IssueCard(self, accountId):
        pass

    @abstractmethod
    def BlockCard(self, cardId):
        pass

    @abstractmethod
    def Authorize(self, cardId, amount):
        pass


class IFraudDetectionService(ABC):
    @abstractmethod
    def Evaluate(self, transactionId):
        pass

    @abstractmethod
    def GetUnreviewedFlags(self):
        pass

    @abstractmethod
    def ReviewFlag(self, flagId):
        pass
