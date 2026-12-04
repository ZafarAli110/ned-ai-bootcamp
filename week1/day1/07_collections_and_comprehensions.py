"""07: Collections (list, tuple, dict, set), slicing, and comprehensions."""

# 1. list (ordered, mutable) & slicing [start:stop:step]
print("=== 1. Lists & Slicing ===")
codes = ["T1", "T2", "T3", "T4", "T5"]
codes.append("T6")
print("first:", codes[0], "| last:", codes[-1])
print("top 3:", codes[:3], "| recent 2:", codes[-2:], "| every other:", codes[::2])

# 2. tuple (ordered, immutable: great for fixed constants)
VALID_PRIORITIES = ("low", "medium", "high")
print("\n=== 2. Tuple ===")
print("Allowed priorities:", VALID_PRIORITIES)

# 3. dict (key -> value) with safe .get()
print("\n=== 3. Dict & .get() ===")
ticket = {"id": 1, "title": "Add health route", "priority": "high", "done": False}
print("title   :", ticket["title"])
print("assignee:", ticket.get("assignee", "Unassigned"))  # safe fallback, no KeyError

# 4. set (unique items, fast membership test)
print("\n=== 4. Set ===")
tags = {"api", "backend", "api", "sql"}
print("unique tags:", sorted(tags), "| has 'api'?", "api" in tags)

# 5. List & Dict comprehensions (plain Python equivalent of filter + map)
print("\n=== 5. Comprehensions ===")
tickets = [
    {"id": 1, "title": "Setup repo", "done": True},
    {"id": 2, "title": "Fix 500 bug", "done": False},
    {"id": 3, "title": "Add tests", "done": False},
]

open_titles = [t["title"] for t in tickets if not t["done"]]
title_by_id = {t["id"]: t["title"] for t in tickets}
print("open_titles:", open_titles)
print("title_by_id:", title_by_id)
