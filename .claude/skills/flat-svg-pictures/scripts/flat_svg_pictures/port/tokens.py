"""Port: tokens. The adapter that implements it is bound in cli/wiring.py."""
from __future__ import annotations

from typing import Protocol

from ..core.errors import Failed
from .binding import Slot


class TokensUnavailable(Failed):
    """tokens could not answer; the command line reports it with exit code 1."""


class Tokens(Protocol):
    """What the use cases need from tokens: one role, a few methods."""

    def fetch(self, key: str) -> str:  # scaffold: replace this example method with the real operations
        """Return the value stored under key; raise TokensUnavailable when it cannot."""


use: Slot[Tokens] = Slot('tokens')
