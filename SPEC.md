# Calculator App

A minimal Flask + SQLite web calculator that performs basic arithmetic, persists every calculation, and displays the history in the browser. This document is the blueprint the harness builds the full application from.

---

## Tech Stack

- Python 3.12+
- Flask (web framework)
- `sqlite3` (Python standard library — no ORM)
- Vanilla HTML / CSS / JavaScript (no frontend framework, no build tooling)

---

## API Endpoints

| Method | Path         | Description                                                        |
|--------|--------------|--------------------------------------------------------------------|
| `POST` | `/calculate` | Perform a calculation, persist it, and return `{"result": <number>}` |
| `GET`  | `/history`   | Return a JSON array of all past calculations, newest first         |
| `GET`  | `/`          | Serve the HTML page                                                |

---

## Request / Response Contracts

### `POST /calculate`

**Request body:**
```json
{"op": "add|subtract|multiply|divide", "a": <number>, "b": <number>}
```

**Success response:**
```json
{"result": <number>}
```

**Error response — divide by zero:**
```json
{"error": "division by zero"}
```
Returned with HTTP status `400`.

### `GET /history`

Returns a JSON array of all calculations, **newest first**. Each item has the shape:
```json
{"id": 1, "op": "add", "a": 2.0, "b": 3.0, "result": 5.0, "created_at": "..."}
```

---

## Database

- Single SQLite file: `calculator.db`
- One table:

```sql
CREATE TABLE calculations (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    op         TEXT NOT NULL,
    a          REAL NOT NULL,
    b          REAL NOT NULL,
    result     REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## HTML Page (`/`)

- A form with two number inputs, an operation dropdown (add / subtract / multiply / divide), and a Calculate button.
- On submit, the page calls `POST /calculate` via `fetch` and displays the result inline, without a page reload.
- Below the form, a table of calculation history loaded from `GET /history` on page load and refreshed after each calculation (newest first).

---

## Out of Scope

- Tests (no `tests/` directory, no pytest)
- CI/CD (no `.github/workflows/`)
- Docker or containerization
- Authentication or user accounts
- Error handling beyond what Flask provides by default
- Any frontend framework or build tooling
