from curl_cffi import requests
from datetime import datetime, timedelta


def run(headers, user_input):
    """Get upcoming scheduled shifts and time-off requests for a date range."""
    base_url = BASE_URL

    # Parse date inputs (default: today to 7 days out)
    start_date = user_input.get("start_date")
    end_date = user_input.get("end_date")

    if not start_date:
        start_date = datetime.now().strftime("%Y-%m-%d")
    if not end_date:
        end_date = (datetime.strptime(start_date, "%Y-%m-%d") + timedelta(days=6)).strftime("%Y-%m-%d")

    # Fetch schedule data
    response = _fetch_schedule(base_url, start_date, end_date, headers)

    # Detect expired session
    if response.status_code == 401:
        return {"status_code": 401, "body": {"error": "Session expired"}}
    if response.status_code == 302 or "sign-in" in response.url:
        return {"status_code": 401, "body": {"error": "Session expired - redirected to login"}}
    if response.status_code != 200:
        return {"status_code": response.status_code, "body": {"error": f"API returned {response.status_code}", "text": response.text[:500]}}

    try:
        data = response.json()
    except Exception:
        if "<html" in response.text.lower() and "sign" in response.text.lower():
            return {"status_code": 401, "body": {"error": "Session expired - received login page"}}
        return {"status_code": 500, "body": {"error": "Failed to parse response"}}

    # Build lookup maps from JSON:API included resources
    included = data.get("included", [])

    users = {}
    jobs = {}
    roles = {}

    for item in included:
        item_type = item.get("type")
        item_id = item.get("id")
        attrs = item.get("attributes", {})
        rels = item.get("relationships", {})

        if item_type == "user":
            users[item_id] = {
                "first_name": attrs.get("firstName", ""),
                "last_name": attrs.get("lastName", ""),
            }
        elif item_type == "job":
            jobs[item_id] = {
                "user_id": (rels.get("user", {}).get("data") or {}).get("id"),
                "level": attrs.get("level"),
            }
        elif item_type == "role":
            roles[item_id] = {
                "name": attrs.get("name", ""),
                "color": attrs.get("color", ""),
            }

    def resolve_employee_name(owner_data):
        """Resolve shift owner (job) -> user -> name."""
        if not owner_data:
            return "Unassigned"
        job_id = owner_data.get("id")
        job = jobs.get(job_id, {})
        user_id = job.get("user_id")
        if user_id:
            user = users.get(user_id, {})
            first = user.get("first_name", "")
            last = user.get("last_name", "")
            return f"{first} {last}".strip() or "Unknown"
        return "Unassigned"

    # Extract shifts
    shifts = []
    for item in included:
        if item.get("type") != "shift":
            continue
        attrs = item.get("attributes", {})
        rels = item.get("relationships", {})

        owner_data = (rels.get("owner", {}).get("data"))
        role_data = (rels.get("role", {}).get("data"))
        role_name = attrs.get("roleName", "")
        if not role_name and role_data:
            role_info = roles.get(role_data.get("id"), {})
            role_name = role_info.get("name", "")

        shifts.append({
            "shift_id": item.get("id"),
            "employee_name": resolve_employee_name(owner_data),
            "role": role_name,
            "start_at": attrs.get("startAt"),
            "end_at": attrs.get("endAt"),
            "is_published": attrs.get("isPublished", False),
            "is_open": attrs.get("isOpen", False),
            "note": attrs.get("note"),
        })

    # Sort shifts by start time
    shifts.sort(key=lambda s: s.get("start_at") or "")

    # Extract time-off requests
    time_off = []
    for item in included:
        if item.get("type") != "timeOff":
            continue
        attrs = item.get("attributes", {})
        rels = item.get("relationships", {})

        job_data = (rels.get("job", {}).get("data"))
        employee_name = resolve_employee_name(job_data)

        time_off.append({
            "employee_name": employee_name,
            "category": attrs.get("category", ""),
            "reason": attrs.get("reason", ""),
            "start_at": attrs.get("startAt"),
            "end_at": attrs.get("endAt"),
            "state": attrs.get("state", ""),
            "is_whole_day": attrs.get("isWholeDay", False),
        })

    time_off.sort(key=lambda t: t.get("start_at") or "")

    return {
        "status_code": 200,
        "body": {
            "start_date": start_date,
            "end_date": end_date,
            "total_shifts": len(shifts),
            "total_time_off": len(time_off),
            "shifts": shifts,
            "time_off": time_off,
        },
    }


# === PRIVATE ===

def _fetch_schedule(base_url, start_date, end_date, headers):
    """Fetch schedule data from the schedule builder API."""
    return requests.get(
        f"{base_url}/schedule_builder/schedule/",
        params={"start_date": start_date, "end_date": end_date},
        headers=headers,
        impersonate="chrome110",
        timeout=30,
    )
