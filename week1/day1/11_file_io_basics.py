"""11: Beginner File I/O: pathlib, text files, CSV, JSON, and FileNotFoundError.

Creates a local `sample_data/` folder (ignored by .gitignore) so you can open
the generated notes.txt, tickets.json, and tickets.csv files in VS Code!
"""

import csv
import json
from pathlib import Path

# 1. Create a folder safely with pathlib.Path (works on Windows, Mac, and Linux)
#    Note: `data_folder` is a Path OBJECT (not a plain string!).
#    Path objects overload `/` to join paths and return a NEW Path object.
#    That is why `notes_file` and `csv_file` have methods like `.open()`, `.read_text()`, `.write_text()`.
data_folder = Path("sample_data")
# Uncomment either line below to show the exact error without flags:
# data_folder.mkdir()                  # 2nd run -> FileExistsError: [Errno 17] File exists: 'sample_data'
# Path("outputs/sample_data").mkdir()  # missing parent -> FileNotFoundError: No such file or directory
data_folder.mkdir(parents=True, exist_ok=True)

# File open modes (passed to `.open(mode)`):
#   "r" = read   (default; fails with FileNotFoundError if missing)
#   "w" = write  (creates file, OR erases & overwrites existing content!)
#   "a" = append (creates file if missing, or adds to the end without erasing)
#   "x" = create (creates a brand-new file; fails if it already exists)

# 2. Write, append, and read a plain text file
notes_file = data_folder / "notes.txt"   # returns a Path object -> sample_data/notes.txt
notes_file.write_text("Line 1: Learned Python basics\n", encoding="utf-8")

# `with ... as file:` opens the file, binds it to the variable `file`,
# and automatically closes it when the indented block finishes (like `using` in C#).
with notes_file.open("a", encoding="utf-8") as file:  # "a" = append to end
    file.write("Line 2: Learned File I/O\n")

print("=== 1. Text File (sample_data/notes.txt) ===")
print(notes_file.read_text(encoding="utf-8").strip())

# 3. Save and load a JSON file (best for lists and dictionaries)
json_file = data_folder / "tickets.json"
tickets = [
    {"id": 1, "title": "Install Python", "status": "done"},
    {"id": 2, "title": "Build FastAPI", "status": "open"},
]
json_file.write_text(json.dumps(tickets, indent=2), encoding="utf-8")

loaded_tickets = json.loads(json_file.read_text(encoding="utf-8"))
print("\n=== 2. JSON File (sample_data/tickets.json) ===")
print(loaded_tickets)

# 4. Write and read a CSV file (best for Excel / spreadsheets)
#    Why "Dict" in DictWriter / DictReader? Each ROW is a dict (mapping column name -> value),
#    instead of a plain list of strings like `csv.reader` gives.
#    Note: CSV stores plain text, so `DictReader` returns values as strings (`'1'`, not `1`).
csv_file = data_folder / "tickets.csv"   # Path object -> has .open() method
with csv_file.open("w", newline="", encoding="utf-8") as file:  # "w" = write/overwrite
    writer = csv.DictWriter(file, fieldnames=["id", "title", "status"])
    writer.writeheader()
    writer.writerows(tickets)

print("\n=== 3. CSV File (sample_data/tickets.csv) ===")
with csv_file.open("r", newline="", encoding="utf-8") as file:  # "r" = read
    for row in csv.DictReader(file):
        print(row)

# 5. Handle a missing file without crashing (try / except)
missing_file = data_folder / "missing.txt"
print("\n=== 4. Handling Missing Files ===")
try:
    missing_file.read_text(encoding="utf-8")
except FileNotFoundError:
    print(f"Handled safely: {missing_file} does not exist yet.")
except Exception as err:
    # `Exception` is the generic catch-all for normal runtime errors (like C# `Exception`).
    # Always catch specific errors first; avoid bare `except:` so Ctrl+C still works.
    print(f"Unexpected error: {err}")
