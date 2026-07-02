# Calculator App — Specification

**Date:** 2026-06-27
**Purpose:** Blueprint for the harness to build a minimal Flask/SQLite calculator web app.

---

## Tech Stack

- Python 3.12+
- Flask (web framework)
- sqlite3 (stdlib — no ORM)
- Vanilla HTML/CSS/JavaScript (no frontend framework)

---

## API Endpoints

| Method | Path         | Description                                              |
|--------|--------------|----------------------------------------------------------|
| `POST` | `/calculate` | Perform a calculation, store result, return `{"result": <number>}` |
| `GET`  | `/history`   | Return JSON array of all past calculations (newest first) |
| `GET`  | `/`          | Serve the HTML page                                      |

### POST /calculate

**Request body:**
```json
{"op": "add|subtract|multiply|divide", "a": <number>, "b": <number>}
```

**Success response (HTTP 200):**
```json
{"result": <number>}
```

**Error response — divide by zero (HTTP 400):**
```json
{"error": "division by zero"}
```

### GET /history

Returns a JSON array of all stored calculations, newest first:

```json
[
  {"id": 1, "op": "add", "a": 2.0, "b": 3.0, "result": 5.0, "created_at": "2026-06-27 12:00:00"}
]
```

### GET /

Serves the HTML calculator page (see HTML Page section below).

---

## Database

- Single SQLite file: `calculator.db` (at the project root)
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

The single-page UI must:

- Display a form containing:
  - Two number inputs (`a` and `b`)
  - An operation dropdown with options: `add`, `subtract`, `multiply`, `divide`
  - A **Calculate** button
- On form submit, call `POST /calculate` via the browser `fetch` API (no page reload)
- Display the returned result inline on the page
- Below the form, render a table showing the full calculation history
- Load the history table from `GET /history` on page load
- Refresh the history table after each successful calculation (newest first)

---

## Error Handling

- Divide-by-zero: return `{"error": "division by zero"}` with HTTP status 400
- All other error handling is left to Flask defaults

---

## Out of Scope

- Tests in this repository
- CI/CD pipelines
- Docker or containerisation
- Authentication or user accounts
- Any frontend framework or build tooling
