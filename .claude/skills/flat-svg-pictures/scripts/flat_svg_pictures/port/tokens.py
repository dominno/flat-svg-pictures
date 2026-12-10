"""Port: tokens. The design-token file the colours come from; the adapter is adapters/tokens.py."""
from __future__ import annotations

from typing import Dict, Protocol

from ..core.errors import Failed
from .binding import Slot


class TokensUnavailable(Failed):
    """The token file could not be read or holds no colour; the command line reports it with exit code 1."""


class Tokens(Protocol):
    def load(self, path: str) -> Dict[str, str]:
        """Colour tokens by name (#rrggbb or #rrggbbaa) from a CSS (custom properties) or JSON file."""


use: Slot[Tokens] = Slot('tokens')
