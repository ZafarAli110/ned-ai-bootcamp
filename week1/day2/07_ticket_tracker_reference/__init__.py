"""Why does `__init__.py` exist?

In Python, putting an `__init__.py` file inside a folder marks that folder as a
**Python package**, which allows dotted imports like `from app import db` or
`uvicorn app.main:app --reload`. It is often completely empty (or just has a docstring).
"""
