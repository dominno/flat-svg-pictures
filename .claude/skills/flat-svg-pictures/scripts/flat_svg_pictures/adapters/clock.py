"""Adapter for the clock port: the system clock, in UTC."""
from __future__ import annotations

from datetime import datetime, timezone


class ClockAdapter:
    def now(self) -> str:
        return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
