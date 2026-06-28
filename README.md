# Calculator App

A minimal Flask web application that performs arithmetic calculations (add, subtract, multiply, divide), stores each result in a SQLite database, and displays a live history table in the browser.

## Running

```bash
pip install -e .
python app.py
```

Then open <http://localhost:5000> in your browser.

## API

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/calculate` | Perform a calculation and store the result |
| `GET`  | `/history`   | Return all past calculations (newest first) |
| `GET`  | `/`          | Serve the HTML frontend |

### POST /calculate

**Request body:**
```json
{"op": "add|subtract|multiply|divide", "a": <number>, "b": <number>}
```

**Success response (HTTP 200):**
```json
{"result": 5.0}
```

**Error response (HTTP 400):**
```json
{"error": "division by zero"}
```
