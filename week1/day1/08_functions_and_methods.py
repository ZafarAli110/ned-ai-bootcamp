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
print("Call 3: None", add_tag_safe("db"))
