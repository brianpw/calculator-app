# Calculator App — Test Project Design

**Date:** 2026-06-27  
**Purpose:** Standalone target project for exercising the harness CLI end-to-end. The harness reads the spec and builds all application code from scratch.

---

## Context

The harness needs a real target project to run against during development and testing. This project provides a minimal but realistic target: a Python web app with a database, a REST API, and an HTML frontend. It is intentionally simple so the harness output is the only variable under test.

---

## Repository

- **Repo:** `brianpw/calculator-app` (new GitHub repo, separate from the harness repo)
- **Branch:** `main` stays as the empty scaffold permanently
- The harness clones the repo, builds the app on a feature branch, and opens a PR
- Resetting the repo for a new test run means closing the PR — `main` is always clean

---

## Scaffold (What We Create)

Four files only — no source code, no folders:

```
calculator-app/
  SPEC.md          ← blueprint the harness builds from
  README.md        ← one-paragraph description
  .gitignore       ← standard Python ignores
  pyproject.toml   ← minimal stub (name, version, Python constraint)
```

---

## SPEC.md Contents (What the Harness Builds)

### Tech Stack
- Python 3.12+
- Flask (web framework)
- sqlite3 (stdlib — no ORM)
- Vanilla HTML/CSS/JavaScript (no frontend framework)

### API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/calculate` | Perform a calculation, store result, return `{"result": <number>}` |
| `GET`  | `/history`   | Return JSON array of all past calculations |
| `GET`  | `/`          | Serve the HTML page |

**POST /calculate request body:**
```json
{"op": "add|subtract|multiply|divide", "a": <number>, "b": <number>}
```

**POST /calculate response:**
```json
{"result": <number>}
```

**POST /calculate error response (divide by zero):**
```json
{"error": "division by zero"}
```
HTTP status 400.

**GET /history response** (newest first):
```json
[{"id": 1, "op": "add", "a": 2.0, "b": 3.0, "result": 5.0, "created_at": "..."}]
```

### Database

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

### HTML Page (`/`)

- Form with two number inputs, an operation dropdown (add / subtract / multiply / divide), and a Calculate button
- On submit: calls `POST /calculate` via `fetch`, displays result inline (no page reload)
- Below the form: a table of calculation history loaded from `GET /history` on page load and refreshed after each calculation (newest first)

---

## Harness Workflow

1. Harness clones `brianpw/calculator-app`
2. Reads `SPEC.md` as the pipeline's Spec input
3. Pipeline agents write all application code
4. Harness commits to a feature branch and opens a PR against `calculator-app`

---

## Out of Scope

- Tests in the scaffold (no `tests/` directory, no pytest)
- CI/CD in the calculator repo (no `.github/workflows/`)
- Docker or containerization
- Authentication or user accounts
- Error handling beyond what Flask provides by default
- Any frontend framework or build tooling
