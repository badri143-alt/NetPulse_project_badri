 is showing failed to load page# Device API

A small FastAPI modular monolith with route, service, repository, and event responsibilities. Device records and alerts are stored in SQLite at `netpulse.db` and persist across server restarts.

## Run NetPulse

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

API documentation is available at `http://127.0.0.1:8000/docs`.

## Device Inventory and Demo Data

`GET /devices` returns all devices by default. It accepts optional `status`,
`device_type`, `search` (case-insensitive name match), `limit` (1-100), and
`offset` query parameters. If an offset is supplied without a limit, the
endpoint returns up to 20 records from that offset.

To add the Hands-on 5 sample devices without duplicating matching names or IP
addresses, run this from the project root:

```bash
python scripts/seed_devices.py
```

The script reports inserted and skipped record counts and keeps existing
records unchanged.

Run the dashboard in a separate terminal while FastAPI is running:

```bash
cd frontend
npm install
npm run build
npm run dev
```

The Vite development proxy forwards `/devices` and `/analytics` to `http://127.0.0.1:8000` by
default. Set `NETPULSE_API_TARGET` before `npm run dev` if FastAPI uses another
local port.

The dashboard supports registering devices and combining name search, status,
and device-type filters. Summary cards always show the complete inventory.
Registration requires a name (1-100 characters), `router`, `switch`, or
`server`, and a valid IPv4 address. The API generates the device ID and defaults
the status to `online`. Existing duplicate handling checks device IDs; it does
not reject repeated names or IP addresses.

## Device Analytics

`GET /analytics/devices` returns overall device and status counts, counts by
device type and status, total alerts, alert counts for every device (including
zero), devices with more than one alert, and the latest alert per device. The
latest alert is selected by timestamp, then alert ID for ties. The total
includes orphan alerts whose device has been deleted; per-device lists and
latest alerts include only devices that still exist. The dashboard refreshes
analytics after device registration and keeps it independent of inventory
filters.

For the Hands-on 7 demonstration, run these commands from the project root:

```powershell
.\.venv\Scripts\python.exe scripts\demo_alerts.py seed
.\.venv\Scripts\python.exe scripts\demo_alerts.py seed
```

The script uses SQLite's backup API before writing, prints the backup path,
and inserts three marked alerts for existing devices. Repeating the seed
inserts zero alerts. Backups and a manifest of the exact demo rows are stored
in the git-ignored `.netpulse-demo` directory; retain the manifest to enable
cleanup. To remove only those rows, after another automatic backup:

```powershell
.\.venv\Scripts\python.exe scripts\demo_alerts.py cleanup
```

Cleanup refuses to proceed if the manifest no longer matches the database. Do
not delete the manifest while demo alerts are present.

## Request IDs and Logs

Each HTTP response includes `X-Request-ID`. A caller may provide a 1-64 character value containing only letters, numbers, underscores, or hyphens; otherwise NetPulse generates a UUID hex value. `request_id` correlates events from one HTTP request. `device_id` identifies a persisted device and may appear in multiple requests.

Application events are one JSON object per line. A status transition can produce records like:

```json
{"device_id":"d2b8d6f0-75d8-4dd3-a63b-c5dcd8138dd0","previous_status":"online","status":"offline","event":"device_status_changed","request_id":"lab-trace-401","level":"info","logger":"app.services.device_service","timestamp":"2026-11-30T10:20:50.395978Z"}
{"device_id":"d2b8d6f0-75d8-4dd3-a63b-c5dcd8138dd0","event":"offline_alert_created","request_id":"lab-trace-401","level":"info","logger":"app.services.device_service","timestamp":"2026-11-30T10:20:50.396271Z"}
{"request_id":"lab-trace-401","method":"PATCH","path":"/devices/{device_id}/status","status_code":200,"duration_ms":33.27,"event":"request_completed","level":"info","logger":"app.main","timestamp":"2026-11-30T10:20:50.424962Z"}
```

In this runtime check, device `d2b8d6f0-75d8-4dd3-a63b-c5dcd8138dd0` moved from online to offline under `lab-trace-401`, and the response returned the same request ID. The persisted alert count increased from two to three. Repeating the offline update with `lab-trace-402` left the count at three.

`INFO` records successful registration and status workflows plus every completed request. `WARNING` records handled 404 and 409 domain errors. `ERROR` records unexpected exceptions with their type and traceback; the HTTP error response does not expose exception details.

The redaction processor masks top-level fields named `password`, `token`, `api_key`, `authorization`, or `secret`, regardless of case. This is a last-resort safety net, not permission to log secrets. Do not log whole request bodies, credentials, connection URLs, personal data, or nested sensitive structures.

## ASGI and WSGI

FastAPI and Uvicorn serve the API through ASGI. Persistence currently uses synchronous SQLAlchemy sessions and repositories. FastAPI runs synchronous `def` route handlers in its worker thread pool, which keeps blocking database calls off the event loop; avoid adding synchronous database work directly to `async def` handlers. This keeps the current repository and transaction model simple, while an async SQLAlchemy migration may be useful if database concurrency becomes a bottleneck.

## Test

```bash
python -m pytest -q
```
