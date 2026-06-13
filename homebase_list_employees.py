from curl_cffi import requests
import json


def run(headers, user_input):
    """Get all employees with contact info, job roles, and status."""
    try:
        response = _fetch_employees(headers)
    except Exception as e:
        return {"status_code": 500, "body": {"error": str(e)}}

    if response.status_code == 401 or "/sign" in response.url:
        return {"status_code": 401, "body": {"error": "Session expired"}}

    if response.status_code != 200:
        return {"status_code": response.status_code, "body": {"error": response.text[:500]}}

    text = response.text

    # Detect login page
    if "sign_in" in text[:2000] or "sign-in" in text[:2000]:
        return {"status_code": 401, "body": {"error": "Session expired"}}

    # The /employees endpoint returns JSON with a "users" key when called with XHR headers.
    # Try parsing as JSON first.
    try:
        data = response.json()
        users = data.get("users", [])
    except (json.JSONDecodeError, ValueError):
        # Fallback: extract JSON "users" array from HTML response
        idx = text.find('"users":')
        if idx == -1:
            return {"status_code": 500, "body": {"error": "Could not find employee data in response"}}

        arr_start = text.find("[", idx)
        if arr_start == -1:
            return {"status_code": 500, "body": {"error": "Could not parse employee data"}}

        bracket_count = 0
        arr_end = arr_start
        for i, c in enumerate(text[arr_start:]):
            if c == "[":
                bracket_count += 1
            elif c == "]":
                bracket_count -= 1
                if bracket_count == 0:
                    arr_end = arr_start + i + 1
                    break

        try:
            users = json.loads(text[arr_start:arr_end])
        except json.JSONDecodeError:
            return {"status_code": 500, "body": {"error": "Failed to parse employee JSON data"}}

    # Clean up avatar URLs (S3 signed URLs expire quickly)
    for user in users:
        avatar = user.get("avatar") or ""
        if avatar and "cdn.joinhomebase.com" not in avatar:
            user["avatar"] = None
        user.pop("avatar_url", None)

    return {"status_code": 200, "body": {"employees": users}}


# === PRIVATE ===

def _fetch_employees(headers):
    """Fetch all employees from the API."""
    base_url = BASE_URL
    return requests.get(
        f"{base_url}/employees",
        headers={
            **headers,
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-Requested-With": "XMLHttpRequest",
        },
        impersonate="chrome131",
        timeout=30,
    )
