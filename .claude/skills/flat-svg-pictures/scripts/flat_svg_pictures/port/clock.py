"""Port: clock. Only manifest timestamps read it; a picture's bytes never hold a time."""
from __future__ import annotations

from typing import Protocol

from .binding import Slot


class Clock(Protocol):
    def now(self) -> str:
        """The current time in UTC as YYYY-MM-DDTHH:MM:SSZ."""


use: Slot[Clock] = Slot('clock')
