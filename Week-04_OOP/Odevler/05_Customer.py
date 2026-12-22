class Customer:
    def __init__(self, name, surname, TC_identification, phone):
        
        self.name = name
        self.surname = surname
        self.TC_identification = TC_identification
        self.phone = phone

    def display_information(self):
        print(f"Customer Information:\nName: {self.name} {self.surname}\n")
        print(f"TC Identification: {self.TC_identification}\nPhone: {self.phone}")
        #return f"Hello, my name is {self.name} {self.surname}."
class Account(Customer):
    def __init__(self, name, surname, TC_identification,
                  phone, account_number, balance):
        super().__init__(name, surname, TC_identification, phone)
        self.account_number = account_number
        self.balance = balance

    def deposit(self, amount):
        try:
            amount = int(amount)
            if amount <= 0:
                raise ValueError("Deposit amount must be positive.")
            self.balance += amount
        except ValueError:
            return "Invalid input. Please enter a valid number."
        return f"Deposited {amount}. New balance is {self.balance}."

    def withdraw(self, amount):
        try:
            amount = int(amount)
            if amount > self.balance:
                raise ValueError("Insufficient funds.")
            elif amount <= 0:
                raise ValueError("Withdrawal amount must be positive.")
            self.balance -= amount
            return f"Withdrew {amount}. New balance is {self.balance}."
        except ValueError as e:
            return str(e)
myAccount_1 = Account("Fevzi", "Demir", "12345678901", "0687123456",
                       "ACC12345", 1000)
print(myAccount_1.display_information())
print(myAccount_1.deposit(2200/7))  # Deposited 500. New balance is 1500.
print(myAccount_1.withdraw(200))  # Withdrew 1200. New balance is 300.
print(myAccount_1.withdraw("abc"))  # Insufficient funds.
assert myAccount_1.withdraw(2200) == "Insufficient funds."
assert myAccount_1.withdraw(-100) == "Withdrawal amount must be positive."
assert myAccount_1.withdraw("abc") == "invalid literal for int() with base 10: 'abc'"
