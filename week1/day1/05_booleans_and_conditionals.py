"""06: Boolean expressions, truthy/falsy values, and if / elif / else."""

# 1. Boolean expressions evaluate to True or False
hours = 6
priority = "high"
is_blocked = False
assignee = None

is_long_task = hours >= 4                       # True
is_urgent = priority == "high"                  # True
needs_attention = is_long_task and is_urgent    # True
can_start = is_urgent and not is_blocked        # True

print("=== 1. Boolean Expressions ===")
print("is_long_task   :", is_long_task)
print("needs_attention:", needs_attention)
print("can_start      :", can_start)

# 2. Truthy vs Falsy in Python
#    Falsy values: False, None, 0, 0.0, "", [], {}
#    Everything else is Truthy!
print("\n=== 2. Truthy vs Falsy ===")
print("bool('')     :", bool("")) 
print("bool(0)      :", bool(0))
print("bool(0.0)    :", bool(0.0))
print("bool([])     :", bool([]))
print("bool({})     :", bool({}))
print("bool('Fix')  :", bool("Fix"))
print("bool(['T1']) :", bool(["T1"]))
print("bool({'id':1}):", bool({"id": 1}))

# 3. if / elif / else + checking None with `is None`
print("\n=== 3. if / elif / else ===")
if priority == "high":
    sla_hours = 4
elif priority == "medium":
    sla_hours = 24
else:
    sla_hours = 72

if assignee is None:
    print(f"Priority={priority} (SLA {sla_hours}h) -> Unassigned")
else:
    print(f"Assigned to {assignee}")
