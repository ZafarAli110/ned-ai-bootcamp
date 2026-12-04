# PSEB / NED University: AI Engineering Bootcamp

Standalone repository for weekly classroom demos, step-by-step student labs, TA starter repos, and instructor guides (aligned with the 13-module curriculum and Microsoft Azure AI-103 certification track).

- **Public Slides Repo:** `/Users/zafar/personal/ned-ai-bootcamp-slides` (GitHub Pages decks built with `agent-slides`)
- **Week 1:** [week1/README.md](./week1/README.md)
  - **Day 1 (Saturday, Classes 1 to 3):** [week1/day1/](./week1/day1/) (`01_` through `10_` ordered Python scripts + Labs 1 to 3)
  - **Day 2 (Sunday, Classes 4 & 5):** [week1/day2/](./week1/day2/) (FastAPI + SQLite + `pytest` + Streamlit demo, Lab 4, Class 5 Project Brief & `starter-repo/`)

## Packages & Installation (Staged by Day)
- **Day 1 (Classes 1 to 3):** **Zero extra packages required.** Every script in `week1/day1/` uses Python's built-in standard library only.
- **Day 2 (Classes 4 & 5):** Only install third-party packages when you reach testing, FastAPI, and Streamlit on Sunday:
  ```bash
  # Create & activate a virtual environment first
  python -m venv .venv
  source .venv/bin/activate        # Windows Git Bash: source .venv/Scripts/activate

  # Install as you introduce each topic in Class 4 (or all at once):
  pip install pytest               # Testing section
  pip install fastapi uvicorn pydantic httpx streamlit python-dotenv
  # Or install everything for Day 2 in one command:
  pip install -r week1/day2/requirements.txt
  ```

## Quick Start (Week 1)
```bash
# Day 1 scripts (no packages needed)
python week1/day1/01_variables_and_types.py
python week1/day1/09_ticket_tracker_combined.py --demo
python week1/day1/10_files_oop_persistence.py --demo

# Day 2 Class 5 starter repo (after activating .venv and installing requirements)
cd week1/day2/starter-repo
pytest -v
```
