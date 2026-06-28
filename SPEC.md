# Calculator App — Specification

## Tech Stack
- Python 3.12+
- Flask (web framework)
- sqlite3 (stdlib — no ORM)
- Vanilla HTML/CSS/JavaScript (no frontend framework)

## API Endpoints

| Method | Path       | Description                                        |
|--------|------------|----------------------------------------------------|
| POST   | /calculate | Perform a calculation, store result, return result |
| GET    | /history   | Return JSON array of all past calculations         |
| GET    | /          | Serve the HTML page                                |

### POST /calculate

Request body:
```json
{"op": "add|subtract|multiply|divide", "a": <number>, "b": <number>}
```

Success response (HTTP 200):
```json
{"result": <number>}
```

Error response — divide by zero (HTTP 400):
```json
{"error": "division by zero"}
```

### GET /history

Response (HTTP 200) — newest first:
```json
[{"id": 1, "op": "add", "a": 2.0, "b": 3.0, "result": 5.0, "created_at": "..."}]
```

### GET /

Returns the HTML page (text/html).

## Database

Single SQLite file: `calculator.db` (created at runtime, not committed).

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

## HTML Page

- Form containing:
  - Two number inputs (operands `a` and `b`)
  - Operation dropdown with options: add, subtract, multiply, divide
  - A "Calculate" button
- On submit: call `POST /calculate` via `fetch` (no page reload); display the result inline on the page
- Below the form: a table showing calculation history loaded from `GET /history`
  - Loaded on page load
  - Refreshed after each calculation
  - Displayed newest first
