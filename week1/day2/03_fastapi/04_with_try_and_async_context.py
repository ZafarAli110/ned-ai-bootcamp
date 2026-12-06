"""Python Refresher: `with`, `try / except / else / finally`, `@contextmanager`, and `@asynccontextmanager`.

Why this file exists:
- In Day 2 you see `with sqlite3.connect(...)`, `try / except httpx.HTTPError`,
  and FastAPI's `@asynccontextmanager async def lifespan(...)`.
- This standalone script builds those 4 ideas step by step using simple file I/O
  and Python's standard library (zero extra packages needed).

Run:
    python 04_with_try_and_async_context.py              # from inside 03_fastapi/
    python 03_fastapi/04_with_try_and_async_context.py   # from inside week1/day2/
"""

import asyncio
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path

sample_dir = Path("sample_data")
sample_dir.mkdir(parents=True, exist_ok=True)
demo_file = sample_dir / "with_try_demo.txt"


# ---------------------------------------------------------------------------
# 1. `with` STATEMENT (Context Manager = Automatic Setup & Cleanup)
#    `with` guarantees the file is closed when the block ends, even if an error happens.
# ---------------------------------------------------------------------------
print("=== 1. `with` Statement (Automatic File Cleanup) ===")
with demo_file.open("w", encoding="utf-8") as f:
    f.write("First line written safely.\n")
    f.write("Second line written safely.\n")

# Outside the `with` block, Python has already closed `f` automatically.
print(f"File closed after `with` block? {f.closed}")


# ---------------------------------------------------------------------------
# 2. `try / except` (Catch Runtime Errors Without Crashing)
# ---------------------------------------------------------------------------
print("\n=== 2. `try / except` (Missing Files & Bad Input) ===")
missing_path = sample_dir / "does_not_exist.txt"

try:
    content = missing_path.read_text(encoding="utf-8")
    print(content)
except FileNotFoundError:
    print(f"Caught FileNotFoundError: '{missing_path}' was not found.")

raw_score = "not_a_number"
try:
    score = int(raw_score)
    print(f"Parsed score: {score}")
except ValueError:
    print(f"Caught ValueError: could not convert '{raw_score}' to int.")


# ---------------------------------------------------------------------------
# 3. `try / except / else / finally` (Full Flow)
#    - `else`    runs ONLY if `try` succeeded with zero errors.
#    - `finally` runs ALWAYS (success or error) — great for guaranteed cleanup.
# ---------------------------------------------------------------------------
print("\n=== 3. Full `try / except / else / finally` Flow ===")
raw_divisor = "2"

try:
    divisor = int(raw_divisor)
    result = 10 / divisor
except ZeroDivisionError:
    print("Error: cannot divide by zero.")
except ValueError:
    print(f"Error: '{raw_divisor}' is not a valid number.")
else:
    print(f"Success! 10 / {divisor} = {result}")
finally:
    print("`finally` block ran: cleanup/check complete.")


# ---------------------------------------------------------------------------
# 4. COMBINING `with` AND `try / except` (Common Real-World Pattern)
# ---------------------------------------------------------------------------
print("\n=== 4. Combining `with` and `try / except` ===")
try:
    with demo_file.open("r", encoding="utf-8") as f:
        lines = f.readlines()
    print(f"Read {len(lines)} lines from {demo_file}.")
except OSError as err:
    print(f"File operation failed: {err}")


# ---------------------------------------------------------------------------
# 5. CUSTOM `@contextmanager` (How `yield` Splits Setup vs. Cleanup)
#    - Code BEFORE `yield` = setup before the `with` body runs.
#    - `yield`             = pauses here while the `with` body runs.
#    - Code AFTER `yield`  = cleanup after the `with` body finishes.
# ---------------------------------------------------------------------------
print("\n=== 5. Custom `@contextmanager` with `yield` ===")


@contextmanager
def open_demo_log(path: Path):
    print("  [setup] Opening log file...")
    file_handle = path.open("a", encoding="utf-8")
    try:
        yield file_handle  # Hands `file_handle` to the `with ... as log:` block
    finally:
        file_handle.close()
        print("  [cleanup] Log file closed automatically.")


with open_demo_log(demo_file) as log:
    log.write("Third line appended via custom contextmanager.\n")
    print("  [body] Appended a line inside the `with` block.")


# ---------------------------------------------------------------------------
# 6. `@asynccontextmanager` + `async with` (Same Pattern as FastAPI's `lifespan`!)
#    Why async? Because startup or shutdown might need `await` (e.g. async DB pool
#    or async HTTP client). FastAPI calls `lifespan` with `async with` automatically.
# ---------------------------------------------------------------------------
print("\n=== 6. `@asynccontextmanager` (How FastAPI's `lifespan` Works) ===")


@asynccontextmanager
async def fake_app_lifespan(app_name: str):
    print(f"  [startup] Starting {app_name} (initializing DB)...")
    await asyncio.sleep(0.05)  # Simulates async startup work
    try:
        yield  # Server handles requests while paused here
    finally:
        await asyncio.sleep(0.05)  # Simulates async shutdown cleanup
        print(f"  [shutdown] Stopped {app_name} cleanly.")


async def run_async_demo() -> None:
    async with fake_app_lifespan("Ticket Tracker API"):
        print("  [running] Server is alive and handling HTTP requests...")


asyncio.run(run_async_demo())
