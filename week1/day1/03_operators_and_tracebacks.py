"""03: Operators (= vs ==, math, logic) and reading tracebacks (TypeError & ValueError)."""

# 1. Arithmetic operators
hours = 4.0
rate = 2500.0
subtotal = hours * rate
total = subtotal + (subtotal * 0.15)

# Division: `/` ALWAYS returns a float; `//` drops the decimal (floor division)
exact_div = 10 / 3        # 3.333333... (float, even 10 / 2 -> 5.0)
whole_days = 10 // 3      # 3           (int floor division)
remainder = 10 % 3        # 1           (modulo / remainder)

print("=== 1. Math & Division (/ vs //) ===")
print(f"subtotal={subtotal:,.2f}, total={total:,.2f}")
print(f"10 / 3  = {exact_div:.2f} (float division)")
print(f"10 // 3 = {whole_days}    (floor / whole division)")
print(f"10 % 3  = {remainder}    (remainder)")

# 2. Assignment (=) vs Comparison (==) and logical keywords (and, or, not)
status = "open"                         # = assigns a value
is_blocked = False
is_open = status == "open"              # == compares two values
is_large = total >= 10000
is_ready = is_open and is_large and not is_blocked   # `not` flips False -> True (like `!` in JS/C#)
print(f"is_open={is_open}, is_large={is_large}, is_ready={is_ready}")

# 3. Two common Day 1 tracebacks
# Uncomment either broken line below during class to trigger the real traceback live!
print("\n=== 2. Debugging Demo 1: TypeError (str + int) ===")
ticket_count = 5
# broken = "Open tickets: " + ticket_count          # TypeError: can only concatenate str (not "int") to str
fixed_concat = "Open tickets: " + str(ticket_count)  # Fix 1: convert int -> str for concatenation
fixed_fstring = f"Open tickets: {ticket_count}"      # Fix 2: use an f-string (preferred)
print(fixed_concat)
print(fixed_fstring)

print("\n=== 3. Debugging Demo 2: ValueError (bad numeric string) ===")
raw_input_hours = "2.5"
# bad_hours = float("three")                 # ValueError: could not convert string to float: 'three'
good_hours = float(raw_input_hours)
print(f"Parsed hours: {good_hours}")
