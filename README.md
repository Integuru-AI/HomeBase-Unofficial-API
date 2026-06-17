# HomeBase Unofficial API

Unofficial Python integrations for HomeBase.

## Integrations

- `homebase_list_employees.py` - `list_employees`.
- `homebase_list_timesheets.py` - `list_timesheets`.
- `homebase_get_upcoming_appointments.py` - `get_upcoming_appointments`.
- `homebase_list_wages.py` - `list_wages`.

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

This unofficial API is built by [Integuru](https://integuru.com).

For custom requests or hosted authentication, contact richard@integuru.com or [schedule time with us](https://calendly.com/d/cqb8-d9x-nbf/integuru).

See the [complete list of APIs by Integuru](https://github.com/Integuru-AI/APIs-by-Integuru).
