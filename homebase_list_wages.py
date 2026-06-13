from curl_cffi import requests


def run(headers, user_input):
    """Get wage rates per employee per role."""
    try:
        response = _fetch_wages(headers)
    except Exception as e:
        return {"status_code": 500, "body": {"error": str(e)}}

    if response.status_code == 401 or "/sign" in response.url:
        return {"status_code": 401, "body": {"error": "Session expired"}}

    if response.status_code != 200:
        return {"status_code": response.status_code, "body": {"error": response.text[:500]}}

    ct = response.headers.get("content-type", "")
    text = response.text
    if "text/html" in ct and ("sign_in" in text or "sign-in" in text):
        return {"status_code": 401, "body": {"error": "Session expired"}}

    data = response.json()
    wages = data.get("rolesWages", [])

    return {"status_code": 200, "body": {"wages": wages}}


# === PRIVATE ===

def _fetch_wages(headers):
    """Fetch wage rates for all employees by role."""
    base_url = BASE_URL
    return requests.get(
        f"{base_url}/employees/roles_wages.json",
        headers={
            **headers,
            "Accept": "application/json",
            "X-Requested-With": "XMLHttpRequest",
        },
        impersonate="chrome131",
        timeout=30,
    )
