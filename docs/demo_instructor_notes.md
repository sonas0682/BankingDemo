# Instructor notes (do not share during initial investigation)

The baseline defect was in `app/services/auth_service.py`: a `TimeoutError` from risk validation was not converted into the intended service-unavailable response, so the API middleware emitted HTTP 500. The approved remediation maps that timeout to a safe HTTP 503 (`RISK_SERVICE_UNAVAILABLE`) while retaining correlation and audit logging. The compressed sleep preserves laptop-friendly runs. A minor operational condition is represented by audit-write failure handling, which preserves a successful login.
