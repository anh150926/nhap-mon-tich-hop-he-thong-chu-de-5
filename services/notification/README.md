# Notification service

TV3 owns this mock destination service (NOT01). It accepts only `channel=mock`
and stores `SIMULATED` notifications locally; it does not send email or SMS.

## API

- `GET /health`
- `POST /notify`
- `GET /notifications?event_id=...&registration_id=...`

A new notification returns `201`; a matching replay returns `200` with the
existing record. Reusing an event with different content, or reusing a
registration ID for a different event, returns `409 EVENT_CONFLICT`. Invalid
payloads and non-mock channels return `422 VALIDATION_ERROR`.

## Configuration and local run

The SQLite file is selected by `NOTIFICATION_DB_PATH`, then `DEMO_DATA_DIR` or
`RUNTIME_DIR`, then the active profile under `runtime/`.

From the project root in PowerShell:

```powershell
$env:NOTIFICATION_DB_PATH = "runtime/default/notification.db"
python -m uvicorn services.notification.app:app --host 127.0.0.1 --port 8004
```

Run the NOT01 tests with `python -m pytest -q tests/test_notification.py`.
