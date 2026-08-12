#Python OOP(Object Oriented Programming)
#variables are data containers
#loops simplify repetitive tasks
#functons block of code that execute specific tasks

#Encapsulation: Wrapping data and methods that operate on that data within a single unit (class) and restricting access to some of the object's components.
class BankAccount:

    def __init__(self, owner, balance):
        self.owner = owner
        self._balance = balance  # '_' signals a private attribute

    # Getter method to read balance
    def get_balance(self):
        return self._balance

    # Setter method to safely update balance with validation
    def deposit(self, amount):
        if amount > 0:
            self._balance += amount
            print(f"Deposited ${amount}. New balance: ${self._balance}")
        else:
            print("Deposit amount must be positive.")

    def get_loan(self, amount):
        # Simple loan approval: approve if requested amount is not greater than current balance
        if amount <= self._balance:
            self._balance += amount
            print(f"Loan approved for ${amount}. New balance: ${self._balance}")
            return True
        else:
            print(f"Loan denied for ${amount}. Insufficient collateral (balance: ${self._balance}).")
            return False
        

# Usage
account = BankAccount("Karen", 500)

# Accessing via public method (Encapsulated access)
print(account.get_balance())  # Output: 500
account.deposit(150)  # Output: Deposited $150. New balance: $650


#Polymorphism allows methods to do different things based on the object calling them

class Animal:

    def speak(self):
        print("Some generic sound")


class Dog(Animal):

    def speak(self):  # Overrides parent method
        print("Woof!")


class Cat(Animal):

    def speak(self):  # Overrides parent method
        print("Meow!")


# Polymorphic behavior in action
animals = [Dog(), Cat()]

for animal in animals:
    animal.speak()  # Output: Woof! then Meow!


#Abstraction: Hiding complex implementation details and showing only essential features of an object.
from abc import ABC, abstractmethod


# Abstract Base Class (Template)
class PaymentProcessor(ABC):

    @abstractmethod
    def process_payment(self, amount):
        """Hidden requirement: Every payment processor must implement this."""
        pass


# Concrete Implementation 1
class CreditCardProcessor(PaymentProcessor):

    def process_payment(self, amount):
        print(f"Processing credit card payment of ${amount}")


# Concrete Implementation 2
class MpesaProcessor(PaymentProcessor):

    def process_payment(self, amount):
        print(f"Processing M-Pesa payment of ${amount}")


# Usage: The user just calls process_payment() without worrying about how each payment type works behind the scenes
payment = MpesaProcessor()
payment.process_payment(100)


#Inheritance allows a class to inherit attributes and methods from another class, promoting code reusability.
# Parent Class (Superclass)
class Vehicle:

    def __init__(self, brand, model):
        self.brand = brand
        self.model = model

    def start_engine(self):
        print(f"The {self.brand} {self.model}'s engine is running.")


# Child Class (Subclass inheriting from Vehicle)
class Car(Vehicle):

    def __init__(self, brand, model, num_doors):
        # Call the parent class constructor using super()
        super().__init__(brand, model)
        self.num_doors = num_doors

    def honk(self):
        print(f"The {self.brand} goes Beep Beep!")


# Usage
my_car = Car("Toyota", "Corolla", 4)

# Inherited method from Vehicle
my_car.start_engine()  # Output: The Toyota Corolla's engine is running.

# Car's own method
my_car.honk()  # Output: The Toyota goes Beep Beep!