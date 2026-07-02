# Calculator App

A minimal Python web application that performs arithmetic operations through a REST API, persists results to a SQLite database, and serves a single-page HTML frontend. Built with Flask and the Python standard library — no ORM, no frontend framework.

## Quick Start

1. Install the package and its dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

2. Start the development server:
   ```bash
   python app.py
   ```

3. Open your browser at [http://localhost:5000](http://localhost:5000)

## API

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/calculate` | Perform a calculation and store the result |
| `GET`  | `/history`   | Return all past calculations (newest first) |
| `GET`  | `/`          | Serve the HTML page |

**POST /calculate — request body:**
```json
{"op": "add|subtract|multiply|divide", "a": <number>, "b": <number>}
```

**POST /calculate — success response:**
```json
{"result": <number>}
```

**POST /calculate — error response (HTTP 400):**
```json
{"error": "division by zero"}
```
