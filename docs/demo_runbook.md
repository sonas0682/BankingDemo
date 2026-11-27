# Demo runbook

1. Run `python scripts/reset_demo.py`.
2. Start the app: `uvicorn app.main:app --reload`.
3. Sign in manually with `user001` / `Password001!`.
4. Run `python load_test/load_runner.py --sessions 2500 --concurrency 40 --seed 42 --incident-mode --output before_fix`.
5. Inspect JSONL component logs in `logs/` and metrics in `runs/before_fix/`.
6. Give representative records to ChatGPT Chat using the prompt below.
7. Give the complete logs and run folder to ChatGPT Work.
8. Ask Work to create the incident artifacts and Codex engineering handoff.
9. Give the handoff and repository to Codex for evidence-led investigation.
10. Ask Codex to propose a minimal fix and wait for approval.
11. Run `pytest` after the approved change.
12. Repeat the exact load test with `--output after_fix`.
13. Compare `summary.json`, `error_summary.csv`, and latency CSVs.

## ChatGPT Chat prompt

Analyze these application logs from a digital banking login incident. Separate expected authentication failures from genuine technical failures. Identify error patterns, likely root causes, evidence, information to investigate, and next troubleshooting steps. Do not assume every HTTP error indicates a defect.

## ChatGPT Work prompt

Analyze the complete banking-login-demo log and run-output folder. Correlate timestamp, correlation ID, session ID, component, HTTP status, and latency. Separate expected authentication failures from technical defects. Determine the incident timeline, affected sessions/users, error distribution, latency pattern, database contribution, downstream-service contribution, and root cause. Clearly label confirmed findings, strong/weak hypotheses, and noise. Create: Technical Incident Analysis, Excel error/session analysis, management PowerPoint, RCA, and a Codex Engineering Handoff with reproduction, representative IDs, signatures, likely source areas, evidence, acceptance criteria, and regression requirements. Do not modify code.

## Codex investigation prompt

Read the technical incident handoff and investigate this repository. Do not change code immediately. Reproduce, trace representative correlation IDs, identify the actual root cause, compare code to report evidence, and present confirmed cause, affected code, smallest safe fix, regression risks, and needed tests. Wait for approval before modifying production code.

## Codex fix prompt

Implement the approved fix. Preserve expected 401, 403, 423, rate limits, database handling, correlation logging, and privacy. Add tests, run the suite, repeat the deterministic incident test, and report root cause, files changed, tests, results, before/after status distribution and latency, and remaining issues.
