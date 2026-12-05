"""01: Variables, core data types, type(), and type conversions (plain Python)."""

# 1. Variables bind names to values (use snake_case in Python)
student_name = "Zafar Ali"     # str   (text)
ticket_id = 101             # int   (whole number)
hours = 3.5                 # float (decimal number)
is_urgent = True            # bool  (True or False, capitalized)
assigned_to = None          # NoneType (no value yet, like null in JS/C#)

print("=== 1. Values and type() ===")
print(student_name, "->", type(student_name))
print(ticket_id, "->", type(ticket_id))
print(hours, "->", type(hours))
print(is_urgent, "->", type(is_urgent))
print(assigned_to, "->", type(assigned_to))

# 2. Type conversions (input() always returns a str, so convert before math!)
raw_hours = "4.5"
raw_priority = "2"

parsed_hours = float(raw_hours)    # "4.5" -> 4.5
parsed_priority = int(raw_priority)  # "2" -> 2
priority_text = str(parsed_priority)  # 2 -> "2"
has_name = bool(student_name)      # non-empty string -> True; "" -> False

print("\n=== 2. Conversions ===")
print("parsed_hours:", parsed_hours, type(parsed_hours))
print("parsed_priority:", parsed_priority, type(parsed_priority))
print("priority_text:", priority_text, type(priority_text))
print("has_name:", has_name, "| bool(''):", bool(""))

# 3. Other Python built-in types (good to know where they are used!)
#    - complex: real + imaginary numbers (`j` in Python), used in signal processing, FFTs, and NumPy/SciPy math
#    - bytes:   raw binary data, used for images, audio, file uploads, and HTTP/encryption
#    - list, tuple, dict, set, range: collection types (covered in depth in files 06 and 07)
signal = 3 + 4j
raw_bytes = b"hello"
print("\n=== 3. Other Built-in Types (Preview) ===")
print("complex:", signal, "->", type(signal), "(scientific/signal math)")
print("bytes  :", raw_bytes, "->", type(raw_bytes), "(files, images, network payloads)")

# 4. Multiple assignment & unpacking (very common in Python and ML!)
a, b = 10, 20
p1 = p2 = "open"
priorities = ["low", "medium", "high"]
low_lvl, mid_lvl, high_lvl = priorities   # Unpack a list into variables (counts must match!)

print("\n=== 4. Multiple Assignment & Unpacking ===")
print("a, b:", a, b, "| p1, p2:", p1, p2)
print("Unpacked:", low_lvl, mid_lvl, high_lvl)
