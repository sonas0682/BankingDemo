# Banking Login Incident Demo

Local FastAPI/SQLite demonstration for tracing an intermittent login incident through structured logs, analysis artifacts, source investigation, and regression validation. It uses dummy deterministic data only.

## Quick start

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/init_db.py
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000. A sample credential is `user001` / `Password001!`.

In another terminal, run deterministic traffic:

```powershell
python load_test/load_runner.py --users 150 --sessions 2500 --concurrency 40 --seed 42 --incident-mode
pytest
```

Logs are JSONL records in `logs/`; run artifacts are in `runs/before_fix/`. Reset everything with `python scripts/reset_demo.py`.

## Layout

`app/` hosts API, services, templates, and component logging; `data/` holds the generated SQLite database; `load_test/` supplies the asyncio/httpx runner; `tests/` covers operational and authentication behaviors; `docs/` contains the demo flow.

The UI intentionally remains small: only login and dashboard are included. No real credentials or banking data are used.
