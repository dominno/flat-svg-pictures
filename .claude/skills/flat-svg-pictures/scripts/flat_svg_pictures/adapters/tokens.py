"""Adapter for the tokens port: reads a token file from disk and parses it with core.colors."""
from __future__ import annotations

from typing import Dict

from ..core import colors
from ..port.tokens import TokensUnavailable


class TokensAdapter:
    def load(self, path: str) -> Dict[str, str]:
        try:
            with open(path, encoding='utf-8') as handle:
                text = handle.read()
        except (OSError, UnicodeDecodeError) as problem:
            raise TokensUnavailable('cannot read the tokens file {}: {}'.format(path, problem))
        found = colors.parse_tokens(text, 'json' if path.lower().endswith('.json') else 'css')
        if not found:
            raise TokensUnavailable('{} holds no colour token (CSS: --name: #rrggbb; JSON: {{"name": "#rrggbb"}})'
                                    .format(path))
        return found
