"""Port: files. The adapter that implements it is bound in cli/wiring.py."""
from __future__ import annotations

from typing import Protocol

from ..core.errors import Failed
from .binding import Slot


class FilesUnavailable(Failed):
    """files could not answer; the command line reports it with exit code 1."""


class Files(Protocol):
    """What the use cases need from files: one role, a few methods."""

    def fetch(self, key: str) -> str:  # scaffold: replace this example method with the real operations
        """Return the value stored under key; raise FilesUnavailable when it cannot."""


use: Slot[Files] = Slot('files')
