"""HTTP(S) endpoint health checks for the Cloud Service Health Monitor."""

from datetime import datetime, timezone
from time import perf_counter
from urllib.parse import urlparse

import requests


def check_endpoint(endpoint: dict, timeout_seconds: int = 5) -> dict:
    """Check one configured HTTP(S) endpoint and return a result record.

    Only add public services that you own or are authorised to monitor.
    TLS certificate verification remains enabled.
    """
    name = str(endpoint.get("name") or "Unnamed endpoint")
    raw_url = endpoint.get("url")
    url = raw_url.strip() if isinstance(raw_url, str) else ""
    checked_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return {
            "checked_at": checked_at,
            "endpoint_name": name,
            "url": url,
            "http_status": None,
            "response_time_ms": None,
            "status": "CONFIG_ERROR",
            "error": "Enter a valid http:// or https:// URL in targets.json.",
        }

    start = perf_counter()
    try:
        response = requests.get(
            url,
            timeout=timeout_seconds,
            allow_redirects=True,
            headers={"User-Agent": "CloudServiceHealthMonitor/1.0"},
        )
        elapsed_ms = round((perf_counter() - start) * 1000, 2)
        healthy = 200 <= response.status_code < 400

        return {
            "checked_at": checked_at,
            "endpoint_name": name,
            "url": url,
            "http_status": response.status_code,
            "response_time_ms": elapsed_ms,
            "status": "UP" if healthy else "DOWN",
            "error": None if healthy else f"HTTP status {response.status_code}",
        }
    except requests.exceptions.Timeout:
        elapsed_ms = round((perf_counter() - start) * 1000, 2)
        return {
            "checked_at": checked_at,
            "endpoint_name": name,
            "url": url,
            "http_status": None,
            "response_time_ms": elapsed_ms,
            "status": "DOWN",
            "error": f"Request timed out after {timeout_seconds} seconds.",
        }
    except requests.exceptions.RequestException as exc:
        elapsed_ms = round((perf_counter() - start) * 1000, 2)
        return {
            "checked_at": checked_at,
            "endpoint_name": name,
            "url": url,
            "http_status": None,
            "response_time_ms": elapsed_ms,
            "status": "DOWN",
            "error": str(exc)[:250],
        }
