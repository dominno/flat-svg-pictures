"""Adapter for the tokens port: the real tokens integration lives here and nowhere else."""
from __future__ import annotations

from ..port.tokens import TokensUnavailable


class TokensAdapter:
    def fetch(self, key: str) -> str:  # scaffold: implement the real operations of the port
        raise TokensUnavailable('TokensAdapter.fetch({!r}) is not implemented yet'.format(key))
