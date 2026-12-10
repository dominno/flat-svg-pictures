"""Port: clock. The adapter that implements it is bound in cli/wiring.py."""
from __future__ import annotations

from typing import Protocol

from ..core.errors import Failed
from .binding import Slot


class ClockUnavailable(Failed):
    """clock could not answer; the command line reports it with exit code 1."""


class Clock(Protocol):
    """What the use cases need from clock: one role, a few methods."""

    def fetch(self, key: str) -> str:  # scaffold: replace this example method with the real operations
        """Return the value stored under key; raise ClockUnavailable when it cannot."""


use: Slot[Clock] = Slot('clock')
