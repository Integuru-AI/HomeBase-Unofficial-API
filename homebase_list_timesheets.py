from curl_cffi import requests
from datetime import datetime
import re


def run(headers, user_input):
    """Get timecard/punch records (clock-in/out) for a date range."""
    start_date = user_input.get("start_date")
    end_date = user_input.get("end_date")
    if not start_date or not end_date:
        return {"status_code": 400, "body": {"error": "start_date and end_date are required (YYYY-MM-DD)"}}

    # Convert YYYY-MM-DD to MM/DD/YYYY for the API
    try:
        sd = datetime.strptime(start_date, "%Y-%m-%d").strftime("%m/%d/%Y")
        ed = datetime.strptime(end_date, "%Y-%m-%d").strftime("%m/%d/%Y")
    except ValueError:
        return {"status_code": 400, "body": {"error": "Invalid date format. Use YYYY-MM-DD."}}

    try:
        response = _fetch_timesheets(headers, sd, ed)
    except Exception as e:
        return {"status_code": 500, "body": {"error": str(e)}}

    if response.status_code == 401 or "/sign" in response.url:
        return {"status_code": 401, "body": {"error": "Session expired"}}

    if response.status_code != 200:
        return {"status_code": response.status_code, "body": {"error": response.text[:500]}}

    # Detect HTML login page redirect
    ct = response.headers.get("content-type", "")
    text = response.text
    if "text/html" in ct and ("sign_in" in text or "sign-in" in text):
        return {"status_code": 401, "body": {"error": "Session expired"}}

    data = response.json()
    return {"status_code": 200, "body": data}


# === PRIVATE ===

def _fetch_timesheets(headers, sd, ed):
    """Fetch timesheet table rows from the API."""
    base_url = BASE_URL
    return requests.get(
        f"{base_url}/timesheets/table_rows",
        params={"start_date": sd, "end_date": ed},
        headers={
            **headers,
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-Requested-With": "XMLHttpRequest",
        },
        impersonate="chrome131",
        timeout=30,
    )
