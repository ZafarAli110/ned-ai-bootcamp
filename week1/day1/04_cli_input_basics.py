"""04: Beginner CLI Input: input(), .strip(), converting numbers, and simple calculator.

In class, uncomment the two `input(...)` lines below to type live values in the terminal!
"""

# 1. Reading text from the user (input() ALWAYS returns a string)
# name = input("Enter your name: ")
# raw_hours = input("Enter hours worked (e.g. 2): ")
# raw_rate = input("Enter hourly rate (e.g. 2000): ")

# Sample values so running this file works immediately without pausing:
name = "  Zafar Ali  "
raw_hours = "2"
raw_rate = "2000"

# 2. Clean text with .strip() and convert strings to numbers with float() / int()
clean_name = name.strip()
hours = float(raw_hours)
rate = float(raw_rate)

# 3. Calculate and display a clean summary (like a simple expense/effort calculator)
subtotal = hours * rate
buffer_cost = subtotal * 0.15
total = subtotal + buffer_cost

print("=== Profile & Effort Summary ===")
print(f"Developer : {clean_name}")
print(f"Hours     : {hours:.1f} hrs")
print(f"Rate      : PKR {rate:,.0f}/hr")
print(f"Total     : PKR {total:,.2f} (includes 15% buffer)")

# 4. Simple unit converter (minutes -> hours)
minutes = 90
converted_hours = minutes / 60
print(f"\nUnit converter: {minutes} minutes = {converted_hours:.2f} hours")
