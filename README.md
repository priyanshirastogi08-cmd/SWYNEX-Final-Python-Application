# Personal Task & Habit Tracker REST API + CLI Client

A production-style Python backend built with **FastAPI**, **Pydantic**, and **SQLite**, paired with a **CLI client** and an automated **pytest** suite.

---

## Features

- **REST API with Interactive Docs:** Full CRUD endpoints (`/items`, `/items/{id}`) plus `/health` and automatic Swagger UI at `/docs`.
- **Pydantic Validation:** Enforces non-blank titles, allowed task/habit types, priority levels (`low`, `medium`, `high`), and statuses (`pending`, `completed`, `archived`).
- **Filtering & Habit Streaks:** Filter items by `status`, `priority`, or `item_type`, and automatically increment `streak` when a habit is marked `completed`.
- **SQLite Persistence:** Stores records in `data/tracker.db` with clean error handling and HTTP status codes.
- **CLI Client (`app/cli.py`):** Interact with the running API from the terminal (`add`, `list`, `complete`, `delete`).
- **Automated Tests (`tests/test_api.py`):** Verifies CRUD workflows, filtering, habit streak increments, and `422`/`404` error responses with `pytest`.

---

## Setup & Installation

Requires **Python 3.10+**:

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
## Author

**Priyanshi Rastogi**  
B.Tech in Computer Science and Engineering, IIIT Pune  
- GitHub: [@priyanshirastogi08-cmd](https://github.com/priyanshirastogi08-cmd)
