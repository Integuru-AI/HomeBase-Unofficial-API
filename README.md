# HomeBase Unofficial API

Unofficial Python integrations for HomeBase.

## Integrations

- `homebase_list_employees.py` - `list_employees` (7,792 live events).
- `homebase_list_timesheets.py` - `list_timesheets` (3,988 live events).
- `homebase_get_upcoming_appointments.py` - `get_upcoming_appointments` (2,391 live events).
- `homebase_list_wages.py` - `list_wages` (8 live events).

## Usage

Each file exposes a `run(input, context)` entrypoint. The runtime is expected to provide:

- `input`: integration-specific request fields.
- `context["headers"]`: authenticated request headers when required.
- `context["base_url"]`: the platform base URL when overriding the default.

Install dependencies:

```bash
pip install -r requirements.txt
```

## Info

This unofficial API is built by [Integuru.ai](https://integuru.ai/).

For custom requests or hosted authentication, contact richard@taiki.online.

See the [complete list of APIs by Integuru](https://github.com/Integuru-AI/APIs-by-Integuru).
