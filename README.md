# Log Viewer API

FastAPI service that reads tab-separated log files and exposes endpoints for viewing and aggregating entries.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

Set `LOG_DIR` to override the default `./logs` directory.

## Endpoints

- `GET /logs` — list entries with optional filters `level`, `component`, `start_time`, `end_time` (format `YYYY-MM-DD HH:MM:SS`).
- `GET /logs/{log_id}` — fetch a specific entry by its ID (`filename:line_number`).
- `GET /logs/stats` — totals grouped by level and component.
- `GET /health` — simple health check.

