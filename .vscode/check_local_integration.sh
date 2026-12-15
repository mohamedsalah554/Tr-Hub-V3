#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "=== TR Hub V3 | Frontend + Backend Integration Check ==="
echo "This check sends read-only HTTP requests to local development servers."
echo "It does not log in, create users, run migrations, or write to Supabase."

python - <<'PY'
import http.cookiejar
import json
import sys
import urllib.error
import urllib.request

checks = []

def request(url, opener=None):
    req = urllib.request.Request(url, headers={"User-Agent": "TR-Hub-V3-local-check/1.0"})
    try:
        response = (opener or urllib.request.build_opener()).open(req, timeout=10)
        return response.status, response.read(1024 * 128).decode("utf-8", "replace"), response.headers
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(1024 * 128).decode("utf-8", "replace"), exc.headers
    except Exception as exc:
        return None, str(exc), {}

print("\n[1/3] Checking frontend on port 5173...")
status, body, headers = request("http://127.0.0.1:5173/")
if status == 200 and ("<html" in body.lower() or "<!doctype" in body.lower()):
    print("PASS: Frontend responds with HTTP 200.")
    checks.append(True)
else:
    print(f"FAIL: Frontend did not return an HTML page (status: {status}).")
    checks.append(False)

print("\n[2/3] Checking Django CSRF endpoint on port 8000...")
jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
status, body, headers = request("http://127.0.0.1:8000/api/accounts/csrf/", opener)
try:
    payload = json.loads(body)
except Exception:
    payload = {}
has_token = isinstance(payload.get("csrfToken"), str) and len(payload["csrfToken"]) > 10
has_cookie = any(cookie.name == "csrftoken" for cookie in jar)
if status == 200 and has_token and has_cookie:
    print("PASS: CSRF endpoint returns HTTP 200 and sets the CSRF cookie.")
    print("PASS: CSRF token is present (value intentionally hidden).")
    checks.append(True)
else:
    print(f"FAIL: CSRF endpoint check failed (HTTP status: {status}; token: {has_token}; cookie: {has_cookie}).")
    checks.append(False)

print("\n[3/3] Checking protected current-user endpoint...")
status, body, _ = request("http://127.0.0.1:8000/api/accounts/me/")
if status in (401, 403):
    print(f"PASS: Protected endpoint correctly rejects an unauthenticated request (HTTP {status}).")
    checks.append(True)
else:
    print(f"FAIL: Expected HTTP 401/403 from protected endpoint; received {status}.")
    checks.append(False)

print("\n=== RESULT ===")
if all(checks):
    print("SUCCESS: Frontend and Backend are responding and the session security endpoints are reachable.")
    print("No credentials were used. No data was changed.")
else:
    print(f"CHECK FAILED: {checks.count(True)}/3 checks passed. Review the server terminals and try again.")
    sys.exit(1)
PY
