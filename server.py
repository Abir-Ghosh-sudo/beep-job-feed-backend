"""Minimal standard-library HTTP API for the job feed.

Run from this directory with: python server.py
"""
import json
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from jobfeed.feed import load, search

ROOT = Path(__file__).resolve().parent
JOBS_FILE = ROOT / "data" / "jobs.json"


def application(environ, start_response):
    if environ.get("REQUEST_METHOD") != "GET":
        body = json.dumps({"error": "Method not allowed"}).encode()
        start_response("405 Method Not Allowed", [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Allow", "GET"),
        ])
        return [body]

    if environ.get("PATH_INFO") != "/jobs":
        body = json.dumps({"error": "Not found"}).encode()
        start_response("404 Not Found", [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
        ])
        return [body]

    params = parse_qs(environ.get("QUERY_STRING", ""), keep_blank_values=False)
    city = params.get("city", [None])[0]
    role = params.get("q", [None])[0]
    fresher_only = params.get("fresher_only", ["true"])[0].lower() not in {
        "0", "false", "no"
    }
    try:
        results = search(load(JOBS_FILE), city=city, role_contains=role,
                         fresher_only=fresher_only)
        body = json.dumps(results, ensure_ascii=False).encode("utf-8")
        status = "200 OK"
    except (OSError, ValueError, TypeError) as exc:
        body = json.dumps({"error": "Unable to load job feed", "detail": str(exc)}).encode()
        status = "500 Internal Server Error"

    start_response(status, [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Cache-Control", "no-store"),
    ])
    return [body]


if __name__ == "__main__":
    port = 8000
    print(f"Job feed API running at http://127.0.0.1:{port}")
    with make_server("0.0.0.0", port, application) as httpd:
        httpd.serve_forever()
