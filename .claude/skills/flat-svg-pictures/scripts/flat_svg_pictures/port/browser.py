"""Port: browser. Optional: screenshots of a picture at a moment of its animation; the adapter is
adapters/browser.py (Playwright with Chromium)."""
from __future__ import annotations

from typing import Protocol

from ..core.capture import Shot
from ..core.errors import Failed
from .binding import Slot


class BrowserUnavailable(Failed):
    """No browser could take the shot; the message starts with "not run:" and says what to install."""


class Browser(Protocol):
    def missing(self) -> str:
        """'' when a browser is ready, else what is missing and how to install it."""

    def capture(self, shot: Shot) -> int:
        """Write shot.out as a PNG with every animation paused at shot.at; the number of bytes written."""


use: Slot[Browser] = Slot('browser')
