# Module 1: Python & Software Engineering Foundations (Week 1)

- **Schedule:** Week 1 only
- **Trainer-led classes:** 4 classes
- **TA-led practical:** 1 project class
- **Trainer Responsibility:** Prepare project brief, starter repo, acceptance criteria and rubric before TA class.
- **Delivery Model:** Classes 1 to 4 are trainer-led instruction and guided practice. Class 5 is a TA-led project session using a brief, starter resources, acceptance criteria, and rubric prepared by the trainer in advance.

---

## Day 1 (Classes 1 to 3)

### Class 1: Python Environment, Syntax, Variables & Data Types

- **Delivery:** Trainer-led
- **Trainer Goal (Learning Outcomes):** Set up a Python workspace; run a script; explain variables and common data types; use input/output and operators.
- **Topics (Trainer Teaching Guide):**
  - Python in AI engineering: scripts, APIs, data workflows
  - Environment setup: Python, VS Code/Jupyter/Colab; run a `.py` file
  - Syntax, indentation, comments, naming conventions
  - Variables and types: `str`, `int`, `float`, `bool`, `None`; `type()`
  - Type conversion and common conversion errors
  - Arithmetic, comparison, and logical operators
  - `input()`, `print()`, f-strings, formatted output
  - Syntax errors vs runtime errors; read a traceback
  - Basic project/file organization
- **Trainer-Led Practice / Demonstration:** Live-code a simple profile/registration script, then a unit converter or expense calculator. Ask students to predict outputs before running code. Demonstrate at least two common errors and how to fix them.
- **TA-Class Project Brief & Guidance:** No TA project yet; students should bring a working Python environment and their Class 1 script to the TA session.
- **Deliverable / Assessment:** Python script runs successfully; student can explain its variables, input, output, and one error they fixed.
- **Tools:** Python; VS Code or Jupyter/Colab

---

### Class 2: Control Flow, Collections, Functions & Problem Decomposition

- **Delivery:** Trainer-led
- **Trainer Goal (Learning Outcomes):** Use conditions, loops, lists and dictionaries; write functions that break a problem into manageable steps.
- **Topics (Trainer Teaching Guide):**
  - Boolean expressions; `if`/`elif`/`else`
  - `for`/`while` loops, `range()`, `break`/`continue`; avoid infinite loops
  - Lists, tuples, dictionaries, sets: use cases and common methods
  - Indexing, slicing, membership tests, iteration
  - List/dictionary comprehensions
  - Functions: parameters, arguments, return values, scope
  - Problem decomposition: input -> processing -> output
  - Input validation and edge cases
- **Trainer-Led Practice / Demonstration:** Build a menu-driven contact or task tracker in stages: add an item, list items, search, and quit. First implement it in one block, then refactor into functions. Have students explain why each data structure was selected.
- **TA-Class Project Brief & Guidance:** Students should extend the tracker with one feature of their choice and prepare to explain their logic to the TA.
- **Deliverable / Assessment:** Program supports add/list/search operations; functions have clear names and return values; basic invalid inputs are handled.
- **Tools:** Python; VS Code or Jupyter/Colab

---

### Class 3: Files, Exceptions, Modules, OOP & Maintainable Code

- **Delivery:** Trainer-led
- **Trainer Goal (Learning Outcomes):** Persist simple data in files; handle expected failures; organize code into reusable modules and basic classes.
- **Topics (Trainer Teaching Guide):**
  - File paths: relative/absolute; `pathlib`
  - Read/write text and CSV files; basic persistence
  - Exceptions: `try`/`except`/`else`/`finally`; catch specific errors
  - Modules, imports, and project folder structure
  - OOP: classes, objects, attributes, methods, `__init__`
  - Composition vs inheritance; when a class is useful
  - Docstrings, type hints, naming, small functions, separation of concerns
  - Virtual environments and dependency installation
  - Configuration and secrets: do not hard-code or commit keys/passwords
- **Trainer-Led Practice / Demonstration:** Refactor the task tracker into functions or a simple class, save records to CSV/JSON, and handle missing or malformed files. Show a clear separation between data, logic, and user interaction.
- **TA-Class Project Brief & Guidance:** Students add persistent storage to their tracker and make sure a restart does not erase saved records.
- **Deliverable / Assessment:** Multi-file or clearly modular program; saved data survives restart; expected file errors are handled; code includes basic docstrings/type hints.
- **Tools:** Python; `pathlib`; `csv`/`json`; virtual environment

---

## Day 2 (Classes 4 to 5)

### Class 4: Git/GitHub, Testing, HTTP/JSON, FastAPI & SQL Foundations

- **Delivery:** Trainer-led
- **Trainer Goal (Learning Outcomes):** Use basic version control and tests; explain HTTP/JSON; build a simple API endpoint and persist records in SQLite.
- **Topics (Trainer Teaching Guide):**
  - Git: repository, working tree, staging, commit, status/log/diff
  - Branches, merge conflicts, `.gitignore`, `README`
  - GitHub: push, feature branch, pull request, code review
  - Testing with `pytest`: test functions, assertions, arrange-act-assert
  - Normal cases, edge cases, invalid input
  - Debugging: tracebacks, breakpoints, reproducing bugs
  - HTTP client/server; request/response lifecycle
  - HTTP methods, status codes, headers, query/path parameters
  - JSON; REST API concepts
  - FastAPI routes, Pydantic validation, automatic API docs
  - SQL: tables, primary keys, `SELECT`/`INSERT`/`UPDATE`/`DELETE`, `WHERE`
  - Parameterized queries and SQL injection prevention
  - SQLite integration; environment variables and secret handling
  - FastAPI routes and Pydantic request/response models
  - Streamlit forms, tables and API calls
- **Trainer-Led Practice / Demonstration:** Demonstrate a small Ticket or Knowledge Record API. Create endpoints to list and add records, validate request bodies, store data in SQLite, and write a few `pytest` tests. Push code to GitHub and show the `README` and API docs.
- **TA-Class Project Brief & Guidance:** The TA should coach students through the trainer-prepared project in Class 5, not introduce a new framework. Students use the supplied starter repo/brief and ask for help debugging and integrating.
- **Deliverable / Assessment:** Repository has meaningful commits, `README`/setup steps, at least two endpoints, SQLite persistence, request validation, and a few passing tests.
- **Tools:** Git; GitHub; `pytest`; FastAPI; Pydantic; SQLite

---

### Class 5: Week 1 Integration Project: Mini Task/Ticket Tracker API

- **Delivery:** TA-led hands-on project
- **Trainer Goal (Learning Outcomes):** Combine Python fundamentals, functions/classes, file or database persistence, Git, API basics, and tests in one small application.
- **Topics (Trainer Teaching Guide):**
  - Project brief, user stories, and acceptance criteria
  - Python functions/classes and clean project structure
  - FastAPI endpoints and request validation
  - SQLite schema and CRUD operations
  - Error handling and invalid-input responses
  - `pytest`: normal, edge, and failure cases
  - Git commits, `README`, setup/run instructions
  - Demo and individual explanation
  - Stretch goals: status updates, priority filters, timestamps
- **TA-Led Practice / Facilitation:** TA facilitates a build session:
  1. Review requirements and split the work into small steps.
  2. Help students plan data fields and endpoint behavior.
  3. Guide implementation without writing the whole solution for them.
  4. Help diagnose Python, API, SQL, and test failures.
  5. Prompt students to test normal, missing-field, invalid-ID, and persistence scenarios.
  6. Check Git commits and `README`.
  7. Record common issues for trainer follow-up. *(Students should do the coding themselves.)*
- **TA-Class Project Brief & Guidance:** Build a Mini Task/Ticket Tracker with a FastAPI backend and a Streamlit user interface. Required: create/list/update tasks; SQLite persistence; input validation; at least three tests; `README`; demo. TA guides milestones and debugging, but students implement the solution. Trainer prepares starter files, sample requests, acceptance criteria and rubric before the session.
- **Deliverable / Assessment:** GitHub repo; working FastAPI API; Streamlit UI for viewing/creating/updating tasks; SQLite persistence; at least three tests; `README` and demo.
  - **Suggested Rubric:** Functionality 30% | Code structure/readability 20% | Tests/validation 20% | Git/`README` 15% | Explanation/demo 15%
- **Tools:** Python; FastAPI; Streamlit; Pydantic; SQLite; `pytest`; Git/GitHub
