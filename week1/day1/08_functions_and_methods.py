"""04: Plain Python functions, parameters, scope, and functions vs methods."""


# 1. Plain function with a default parameter
def calculate_total(hours, rate, buffer=0.15):
    """Return total cost including an engineering buffer."""
    subtotal = hours * rate       # local variable (only exists inside this function)
    return subtotal * (1 + buffer)


def format_estimate(title, hours, rate):
    """Combine cleaning, math, and formatting in a reusable helper."""
    clean_title = title.strip()
    total = calculate_total(hours, rate)
    return f"{clean_title} -> {hours:.1f} hrs -> PKR {total:,.2f}"


def add(x, y):
    """Return the sum of two numbers."""
    return x + y

print("=== 1. Calling Plain Functions ===")
print("docstring of add:", add.__doc__)
print(format_estimate("  Build login page  ", 4.0, 2500.0))
print("Custom 20% buffer:", calculate_total(4.0, 2500.0, buffer=0.20))

# 2. Functions vs Methods (key mental model!)
#    - Standalone function: fn(value)      e.g. len(items), print(x), type(x)
#    - Method on an object: value.method() e.g. text.upper(), items.append(x)
print("\n=== 2. Functions vs Methods ===")
items = ["setup", "api"]
print("Function len(items):", len(items))

items.append("tests")             # method mutates the list
print("After items.append('tests'):", items)

label = "high priority"
print("Function len(label):", len(label))
print("Method label.upper():", label.upper())


# 3. Classic Python trap: NEVER use a mutable default like items=[]
def add_tag_safe(tag, tags = None):
    """Create a fresh list when caller does not pass one."""
    if tags is None:
        tags = []
    tags.append(tag)
    return tags


print("\n=== 3. Safe Default Argument ===")
print("Call 1:", add_tag_safe("api"))
print("Call 2:", add_tag_safe("auth"))


# 4. Local vs Global scope
#    Variables created inside a function are LOCAL and do not overwrite global ones.
#    (Python has a `global` keyword to mutate globals, but passing arguments & returning is much cleaner!)
app_name = "Ticket Tracker"       # global variable


def show_scope():
    app_name = "Local Copy"       # local variable (only lives inside this function)
    print("Inside function :", app_name)


print("\n=== 4. Local vs Global Scope ===")
show_scope()
print("Outside function:", app_name)


# 5. *args (any number of positional args -> tuple) and **kwargs (keyword args -> dict)
def total_hours(*hours_list):
    """Add any number of hour values."""
    return sum(hours_list)


def print_ticket_info(title, **details):
    """Accept extra named fields as a dictionary."""
    print(f"Ticket: {title} | extra details: {details}")


print("\n=== 5. *args, **kwargs & Unpacking ===")
print("total_hours(2, 3.5, 1):", total_hours(2, 3.5, 1))
print_ticket_info("Fix bug", priority="high", owner="Ayesha")  # details is a dict
print_ticket_info("Write docs")                                # optional! details is {}
# print_ticket_info("Fix bug", "high")                         # TypeError: **details only accepts name=value args

# Unpacking a dict into keyword arguments with ** (you will see `Ticket(**row)` in Class 3!)
sample_args = {"hours": 2.0, "rate": 3000.0}
print("Unpacked **dict:", calculate_total(**sample_args))


# Combining regular params, *args (tuple), and **kwargs (dict) in one function
# Order must always be: regular -> *args -> **kwargs
def log_session(student, *scores, **metadata):
    print(f"Student: {student} | scores (tuple): {scores} | metadata (dict): {metadata}")


log_session("Fatima", 80, 90, 95, topic="OOP", mode="live")
log_session("Zain")  # both optional -> scores=(), metadata={}

# Unpacking BOTH *list and **dict when calling:
scores_list = [75, 85]
meta_dict = {"topic": "Functions", "graded": True}
log_session("Zain", *scores_list, **meta_dict)


# 6. Lambda: a tiny one-line anonymous function (like `x => x * 2` in JS / C#)
# Normal function
def double(x):
    return x * 2

# Equivalent lambda (no name, no `def`, no `return` keyword)
double_lambda = lambda x: x * 2
print("Normal double function: ", double(2))
print("Normal double_lambda: ", double_lambda(2))

#    Most useful as a `key=` for sorting!
tasks = [("Docs", 1), ("FastAPI", 4), ("Setup", 2)]

def get_hours(item):
    return item[1]

sorted_by_hours = sorted(tasks, key=get_hours)
print("Sorted by hours without lambda:", sorted_by_hours)

print("\n=== 6. Lambda (Quick One-Line Function) ===")
sorted_by_hours = sorted(tasks, key=lambda item: item[1])
print("Sorted by hours with lambda:", sorted_by_hours)


# 7. Bonus: What a Decorator (`@name`) Does
#    A decorator wraps a function to add behavior without editing its body.
#    (You will use built-in decorators like `@dataclass` in Class 3 and `@app.get` on Day 2!)
def make_uppercase(func):
    def wrapper():
        return func().upper()
    return wrapper


@make_uppercase
def greet():
    return "hello bootcamp"


print("\n=== 7. Bonus: Simple Decorator ===")
print(greet())
print("Call 3: None", add_tag_safe("db"))
