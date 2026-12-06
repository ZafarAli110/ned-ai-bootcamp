"""02: String methods and step-by-step f-string formatting."""

raw_title = "   fix Login Timeout   "
hours = 3.5
hourly_rate = 2500.0
total = hours * hourly_rate * 1.15  # 15% buffer

# 1. Everyday string methods (called with a dot on a string)
clean_title = raw_title #raw_title.strip()                 # remove leading/trailing spaces
lower_title = clean_title.lower()               # lowercase
upper_title = clean_title.upper()               # UPPERCASE
fixed_title = clean_title.replace("Login", "Auth")
words = clean_title.split()                     # split into a list of words

print("=== 1. String Methods ===")
print("strip()  :", clean_title)
print("lower()  :", lower_title)
print("upper()  :", upper_title)
print("replace():", fixed_title)
print("split()  :", words)

# 2. String concatenation (`+` joins strings into ONE string; no auto space)
first_name = "Ayesha"
last_name = "Khan"
full_name = first_name + " " + last_name
print("\n=== 2. String Concatenation (+) vs Comma (,) in print() ===")
print("Concat with + :", full_name)
print("With number   :", "Ticket #" + str(101))  # `+` requires str on both sides (else TypeError)

# Comma `,` inside print() is NOT concatenation: it passes separate arguments to print().
# print() automatically puts a space between them and converts numbers to text for display.
print("Comma in print:", "Ticket #", 101, "| Hours:", hours)

# 3. Basic f-strings: put `f` before quotes and variables/math inside { }
print("\n=== 3. Basic f-strings ===")
print(f"Ticket: {fixed_title}")
print(f"Double hours: {hours * 2}")

# 4. Number formatting inside f-strings: {value:format_spec}
#    Everything AFTER the colon `:` tells Python how to display the number:
#      .1f   -> fixed decimal (f) with 1 digit, rounded        (3.56 -> 3.6)
#      .2f   -> fixed decimal (f) with 2 digits after the dot  (3.5 -> 3.50)
#      ,     -> add thousand-separator commas                  (2500 -> 2,500)
#      ,.0f  -> commas + 0 decimal places                      (2500.0 -> 2,500)
#      ,.2f  -> commas + 2 decimal places                      (10062.5 -> 10,062.50)
print("\n=== 3. f-string Number Format Specifiers ===")
print(f"Raw number   : {total}")
print(f"1 dec rounded: {3.56:.1f} (from 3.56)")
print(f"1 decimal    : {hours:.1f} hrs")
print(f"Commas, 0 dec: PKR {hourly_rate:,.0f}/hr")
print(f"Commas, 2 dec: PKR {total:,.2f} (with 15% buffer)")
