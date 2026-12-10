"""Adapter for the clock port: the real clock integration lives here and nowhere else."""
from __future__ import annotations

from ..port.clock import ClockUnavailable


class ClockAdapter:
    def fetch(self, key: str) -> str:  # scaffold: implement the real operations of the port
        raise ClockUnavailable('ClockAdapter.fetch({!r}) is not implemented yet'.format(key))
