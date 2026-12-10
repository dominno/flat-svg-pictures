"""Adapter for the browser port: the real browser integration lives here and nowhere else."""
from __future__ import annotations

from ..port.browser import BrowserUnavailable


class BrowserAdapter:
    def fetch(self, key: str) -> str:  # scaffold: implement the real operations of the port
        raise BrowserUnavailable('BrowserAdapter.fetch({!r}) is not implemented yet'.format(key))
