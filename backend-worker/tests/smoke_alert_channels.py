#!/usr/bin/env python3
"""Live smoke checks for alert delivery channels.

This script hits a running backend-worker API and validates:
1) Alert can be created with a specific channel enabled
2) /test execution returns a run_id
3) At least one delivery record is written for that run/channel
"""

from __future__ import annotations

import argparse
import sys
import time
import json
from dataclasses import dataclass
from urllib import error, request


@dataclass(frozen=True)
class ChannelConfig:
    name: str
    flags: dict[str, bool]


CHANNEL_CONFIGS = {
    "email": ChannelConfig(
        name="email",
        flags={
            "email_enabled": True,
            "telegram_enabled": False,
            "whatsapp_enabled": False,
            "slack_enabled": False,
            "discord_enabled": False,
        },
    ),
    "telegram": ChannelConfig(
        name="telegram",
        flags={
            "email_enabled": False,
            "telegram_enabled": True,
            "whatsapp_enabled": False,
            "slack_enabled": False,
            "discord_enabled": False,
        },
    ),
    "slack": ChannelConfig(
        name="slack",
        flags={
            "email_enabled": False,
            "telegram_enabled": False,
            "whatsapp_enabled": False,
            "slack_enabled": True,
            "discord_enabled": False,
        },
    ),
    "discord": ChannelConfig(
        name="discord",
        flags={
            "email_enabled": False,
            "telegram_enabled": False,
            "whatsapp_enabled": False,
            "slack_enabled": False,
            "discord_enabled": True,
        },
    ),
}


def build_alert_payload(channel: ChannelConfig, run_suffix: str) -> dict:
    return {
        "name": f"smoke-{channel.name}-{run_suffix}",
        "query": "openai",
        "sources": ["reddit"],
        "mode": "keyword",
        "frequency": "realtime",
        "schedule_interval_minutes": 15,
        "filters": {
            "time_range": "week",
            "min_engagement": 1,
            "subreddits": [],
        },
        "timezone": "UTC",
        **channel.flags,
    }


class ApiClient:
    def __init__(self, base_url: str, timeout: float = 20.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method: str, path: str, payload: dict | None = None) -> dict | list | None:
        url = f"{self.base_url}{path}"
        body = None
        headers = {"Accept": "application/json"}
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"

        req = request.Request(url=url, data=body, headers=headers, method=method)
        try:
            with request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                if not raw:
                    return None
                return json.loads(raw)
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8")
            raise RuntimeError(f"{method} {path} failed: HTTP {exc.code} {detail}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"{method} {path} failed: {exc.reason}") from exc

    def get(self, path: str) -> dict | list | None:
        return self._request("GET", path)

    def post(self, path: str, json_payload: dict | None = None) -> dict | list | None:
        return self._request("POST", path, payload=json_payload)

    def delete(self, path: str) -> dict | list | None:
        return self._request("DELETE", path)


def wait_for_deliveries(
    client: ApiClient,
    alert_id: str,
    run_id: str,
    timeout_seconds: int,
    poll_interval_seconds: float,
) -> list[dict]:
    deadline = time.time() + timeout_seconds
    deliveries_path = f"/api/alerts/{alert_id}/runs/{run_id}/deliveries"

    while time.time() < deadline:
        deliveries = client.get(deliveries_path) or []
        if deliveries:
            return deliveries
        time.sleep(poll_interval_seconds)

    return []


def run_channel_smoke(
    client: ApiClient,
    channel: ChannelConfig,
    timeout_seconds: int,
    poll_interval_seconds: float,
) -> tuple[bool, str]:
    run_suffix = str(int(time.time()))
    payload = build_alert_payload(channel, run_suffix)

    alert = client.post("/api/alerts", json_payload=payload)
    if not isinstance(alert, dict):
        return False, f"[{channel.name}] invalid create alert response: {alert}"
    alert_id = alert["id"]

    try:
        test_payload = client.post(f"/api/alerts/{alert_id}/test", json_payload={})
        if not isinstance(test_payload, dict):
            return False, f"[{channel.name}] invalid test alert response: {test_payload}"
        run_id = test_payload.get("run_id")

        if not run_id:
            return False, f"[{channel.name}] no run_id returned (likely no new results)"

        deliveries = wait_for_deliveries(
            client=client,
            alert_id=alert_id,
            run_id=run_id,
            timeout_seconds=timeout_seconds,
            poll_interval_seconds=poll_interval_seconds,
        )
        if not deliveries:
            return False, f"[{channel.name}] no deliveries found for run {run_id}"

        channel_deliveries = [d for d in deliveries if d.get("channel") == channel.name]
        if not channel_deliveries:
            return False, f"[{channel.name}] deliveries exist but none for expected channel"

        latest = channel_deliveries[0]
        return True, (
            f"[{channel.name}] delivery recorded "
            f"(status={latest.get('status')}, provider_id={latest.get('provider_id')})"
        )
    finally:
        client.delete(f"/api/alerts/{alert_id}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run alert delivery smoke checks")
    parser.add_argument(
        "--base-url",
        default="http://localhost:8000",
        help="Backend worker API base URL (default: http://localhost:8000)",
    )
    parser.add_argument(
        "--channels",
        default="email,telegram,slack,discord",
        help="Comma-separated channels to test",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=int,
        default=45,
        help="Max wait for delivery records per channel",
    )
    parser.add_argument(
        "--poll-interval-seconds",
        type=float,
        default=2.0,
        help="Polling interval for delivery checks",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    selected = [s.strip().lower() for s in args.channels.split(",") if s.strip()]

    unknown = [s for s in selected if s not in CHANNEL_CONFIGS]
    if unknown:
        print(f"Unknown channels: {', '.join(unknown)}")
        return 2

    overall_ok = True
    client = ApiClient(base_url=args.base_url, timeout=20.0)
    for name in selected:
        ok, message = run_channel_smoke(
            client=client,
            channel=CHANNEL_CONFIGS[name],
            timeout_seconds=args.timeout_seconds,
            poll_interval_seconds=args.poll_interval_seconds,
        )
        print(message)
        if not ok:
            overall_ok = False

    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
