# Architecture

Browser → FastAPI middleware → authentication service → SQLite/risk validation/session service → dashboard. Every request receives an `X-Correlation-ID`; component JSONL logs use the same ID and successful workflows also carry a session ID. The controlled database and latency injections produce operational noise for investigation.
