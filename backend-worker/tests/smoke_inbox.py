#!/usr/bin/env python3
"""
Basic smoke checks for /api/inbox endpoints.

Usage:
  python3 tests/smoke_inbox.py --base-url http://localhost:8000
"""

from __future__ import annotations

import argparse
import json
import sys

try:
    import httpx
except ModuleNotFoundError as exc:
    raise SystemExit(
        "Missing dependency: httpx. Install in your active environment first "
        "(e.g. pip install httpx)."
    ) from exc


def _print_json(label: str, payload: object) -> None:
    print(f"\n{label}")
    print(json.dumps(payload, indent=2, default=str))


def main() -> int:
    parser = argparse.ArgumentParser(description="Smoke test inbox endpoints")
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--timeout-seconds", type=float, default=20.0)
    args = parser.parse_args()

    base = args.base_url.rstrip("/")
    timeout = httpx.Timeout(args.timeout_seconds)

    with httpx.Client(timeout=timeout) as client:
        unread_resp = client.get(f"{base}/api/inbox/unread-count")
        unread_resp.raise_for_status()
        unread = unread_resp.json()
        _print_json("Unread count", unread)

        list_resp = client.get(f"{base}/api/inbox", params={"status": "all", "limit": 10})
        list_resp.raise_for_status()
        notifications = list_resp.json()
        _print_json("Inbox list (first page)", notifications)

        first_unread = next((item for item in notifications if item.get("status") == "unread"), None)
        if first_unread:
            mark_resp = client.post(f"{base}/api/inbox/{first_unread['id']}/read")
            mark_resp.raise_for_status()
            _print_json("Marked single notification read", mark_resp.json())
        else:
            print("\nNo unread notification found in first page; skipping single mark-read check.")

        mark_all_resp = client.post(f"{base}/api/inbox/read-all")
        mark_all_resp.raise_for_status()
        _print_json("Mark all read response", mark_all_resp.json())

        unread_after_resp = client.get(f"{base}/api/inbox/unread-count")
        unread_after_resp.raise_for_status()
        _print_json("Unread count after mark-all", unread_after_resp.json())

    print("\nInbox smoke test completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
