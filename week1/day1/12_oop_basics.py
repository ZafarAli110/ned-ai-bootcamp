"""11: OOP Basics: classes, objects, __init__, self, Inheritance, and Composition."""


# 1. Basic class: bundles data (attributes) + behavior (methods)
class Ticket:
    """Represents one task or support ticket."""

    def __init__(self, title, priority="medium"):
        # `self` is the object being created (like `this` in JS/C#)
        self.title = title.strip()
        self.priority = priority
        self.status = "open"

    def mark_done(self):
        """Method that changes this ticket's status."""
        self.status = "done"

    def summary(self):
        """Method that returns a formatted description of this ticket."""
        return f"[{self.priority.upper()}] ({self.status}) {self.title}"


print("=== 1. Creating Objects & Calling Methods ===")
t1 = Ticket("Set up Python environment", priority="high")
t2 = Ticket("Practice File I/O")
t1.mark_done()
print(t1.summary())
print(t2.summary())


# 2. INHERITANCE ("IS-A"): easy to spot by syntax: `class Child(Parent):`
#    Rule of thumb: "Is X a specialized kind of Y?" -> Consider inheritance.
class BugTicket(Ticket):
    """Uses INHERITANCE: BugTicket IS A Ticket with an extra `severity` field."""

    def __init__(self, title, severity="critical"):
        super().__init__(title, priority="high")  # call parent Ticket.__init__
        self.severity = severity

    def summary(self):
        return f"[BUG:{self.severity.upper()}] ({self.status}) {self.title}"


print("\n=== 2. Inheritance: class BugTicket(Ticket) ===")
bug = BugTicket("Fix login 500 error", severity="p1")
print(bug.summary())


# 3. COMPOSITION ("HAS-A"): 3 clues to spot it (no special keyword!)
#    Clue 1: Normal class header (no parent class inside parentheses).
#    Clue 2: Stores another object on `self` inside `__init__` (`self.sender = sender`).
#    Clue 3: Delegates work by calling a method on that stored object (`self.sender.deliver(...)`).
#    Rule of thumb: "Does X use or contain a Y to do part of its job?" -> Use composition.
class EmailSender:
    """Component #1: knows how to deliver an email."""

    def deliver(self, recipient, body):
        print(f"  Email to {recipient}: {body}")


class SmsSender:
    """Component #2: knows how to deliver an SMS."""

    def deliver(self, recipient, body):
        print(f"  SMS to {recipient}: {body}")


class OrderProcessor:
    """Whole class: USES COMPOSITION because it HAS A sender inside `self`."""

    # Clue 1: No `(EmailSender)` in the class header.
    # Clue 2: `sender` is passed in and stored on `self` inside `__init__`.
    def __init__(self, sender):
        self.sender = sender  # <-- Composition link ("OrderProcessor HAS A sender")

    def checkout(self, customer_contact, order_id):
        print(f"Processing order #{order_id}...")
        # Clue 3: Delegation: OrderProcessor asks `self.sender` to do the sending.
        self.sender.deliver(customer_contact, f"Order #{order_id} confirmed.")


print("\n=== 3. Composition: Swapping Components Without Changing OrderProcessor ===")
email_checkout = OrderProcessor(EmailSender())
email_checkout.checkout("student@example.com", 101)

sms_checkout = OrderProcessor(SmsSender())
sms_checkout.checkout("+92-300-0000000", 102)


# 4. ENCAPSULATION: hide internal data and only change it through safe methods
#    Note: Python uses a leading underscore `_balance` by convention ("internal, don't touch directly").
class Wallet:
    """Protects `_balance` so nobody can set a negative balance directly."""

    def __init__(self, balance=0):
        self._balance = balance   # single `_` = internal attribute (convention, like C# private)

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit must be positive.")
        self._balance += amount

    def get_balance(self):
        return self._balance


print("\n=== 4. Encapsulation: Safe State Updates ===")
wallet = Wallet(1000)
wallet.deposit(500)
print("Wallet balance:", wallet.get_balance())


# 5. POLYMORPHISM & METHOD OVERRIDING:
#    - Method Overriding: BugTicket already overrode Ticket's `summary()` above!
#    - Polymorphism: one loop calls `.summary()` on different object types and each responds its own way.
print("\n=== 5. Polymorphism & Method Overriding ===")
all_items = [t1, t2, bug]   # Mix of Ticket and BugTicket objects
for item in all_items:
    print(" ->", item.summary())


# 6. METHOD OVERLOADING in Python (important difference from C# / Java!):
#    Python does NOT allow two `def` methods with the same name in one class.
#    Instead, use optional default parameters to support multiple call styles!
class Calculator:
    def add(self, a, b, c=0):
        return a + b + c


print("\n=== 6. Method Overloading via Default Parameters ===")
calc = Calculator()
print("add(2, 3)    =", calc.add(2, 3))
print("add(2, 3, 4) =", calc.add(2, 3, 4))


# 7. BONUS (Good to Know): Inner Classes
#    A class defined inside another class. Rare in everyday Python (top-level classes + composition
#    are preferred), but you may see it for tightly scoped helpers or config blocks (e.g. `class Meta:`).
class Car:
    def __init__(self, brand):
        self.brand = brand
        self.engine = self.Engine()  # create an instance of the inner class

    class Engine:
        def start(self):
            return "Engine started"


print("\n=== 7. Bonus: Inner Class ===")
car = Car("Toyota")
print(f"{car.brand}: {car.engine.start()}")
