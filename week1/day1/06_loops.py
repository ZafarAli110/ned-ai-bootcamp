"""07: Loops (for, range, while, break, continue) and avoiding infinite loops."""

# 1. for loop over a list
print("=== 1. for Loop Over Items ===")
for level in ["low", "medium", "high"]:
    print(f"- priority option: {level}")

# 2. for loop with range(start, stop, step)
print("\n=== 2. range() ===")
for num in range(1, 4):        # 1, 2, 3 (stop value 4 is excluded)
    print(f"Ticket #{num}")

for even in range(0, 10, 2):   # 0, 2, 4, 6, 8 (step by 2)
    print("even:", even)

for x in "hello":                # iterate over characters in a string
    print("char:", x)

# 3. while loop with a clear stopping condition (avoid infinite loops!)
print("\n=== 3. while Loop (Always Update the Condition!) ===")
retries = 3
while retries > 0:
    print(f"Attempt remaining: {retries}")
    retries -= 1               # Without this line -> INFINITE LOOP!

# 4. break (exit loop now) and continue (skip to next iteration)
print("\n=== 4. break and continue ===")
simulated_inputs = ["   ", "Fix 500 error", "Add pytest tests", "q"]
idx = 0

while idx < len(simulated_inputs):
    raw = simulated_inputs[idx].strip()
    idx += 1

    if raw == "q":
        print("Quit received -> break")
        break
    if not raw:
        print("Blank input skipped -> continue")
        continue
    print(f"Accepted ticket: {raw}")
