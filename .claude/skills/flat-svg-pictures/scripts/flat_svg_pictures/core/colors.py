"""Colours and design tokens: normalise a colour value and read colour tokens from CSS or JSON text. Pure."""
from __future__ import annotations

import json
import re
from typing import Dict, Iterator, Optional, Tuple

from .errors import Refused

NOT_A_COLOUR = {'none', 'transparent', 'currentcolor', 'inherit', 'initial', 'unset', ''}
HEX = re.compile(r'^#([0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$')
RGB = re.compile(r'^rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+%?)\s*)?\)$', re.I)
NAMED = re.compile(r'^[a-zA-Z]+$')
CSS_TOKEN = re.compile(r'--([\w-]+)\s*:\s*([^;}]+)')
CSS_COMMENT = re.compile(r'/\*.*?\*/', re.S)
# Colour literals inside CSS text (a <style> block): hex and rgb()/rgba().
LITERAL_IN_CSS = re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)', re.I)


def normalize(value: str) -> Optional[str]:
    """Lowercase #rrggbb (or #rrggbbaa when translucent) for a colour, the lowercase name for a named colour, and
    None for what paints no literal colour (none, url(...), var(...), currentColor)."""
    text = value.strip()
    lowered = text.lower()
    if lowered in NOT_A_COLOUR or lowered.startswith(('url(', 'var(')):
        return None
    if HEX.match(text):
        digits = text[1:].lower()
        if len(digits) in (3, 4):
            digits = ''.join(digit * 2 for digit in digits)
        return '#' + (digits[:6] if digits[6:] == 'ff' else digits)
    match = RGB.match(text)
    if match:
        return _from_rgb(match.groups())
    return lowered if NAMED.match(text) else None


def _from_rgb(parts: Tuple[Optional[str], ...]) -> str:
    red, green, blue, alpha = parts
    digits = ''.join('{:02x}'.format(min(255, round(float(part or 0)))) for part in (red, green, blue))
    if alpha is None:
        return '#' + digits
    level = float(alpha[:-1]) / 100 if alpha.endswith('%') else float(alpha)
    return '#' + digits + ('' if level >= 1 else '{:02x}'.format(round(level * 255)))


def is_literal(value: str) -> bool:
    """Whether the value paints a literal colour (hex, rgb() or a colour name)."""
    return normalize(value) is not None


def parse_tokens(text: str, kind: str) -> Dict[str, str]:
    """Colour tokens by name: from CSS custom properties (`--crate: #c8a165;`) when kind is 'css', or from JSON
    (flat `{"crate": "#c8a165"}` or nested design-token groups with "$value", names joined with '-')."""
    if kind == 'json':
        try:
            data = json.loads(text)
        except ValueError as problem:
            raise Refused('the tokens file is not valid JSON: {}'.format(problem))
        pairs = _json_pairs(data, '')
    else:
        pairs = ((name, value) for name, value in CSS_TOKEN.findall(CSS_COMMENT.sub('', text)))
    tokens = {}
    for name, value in pairs:
        colour = normalize(value) if isinstance(value, str) else None
        if colour and colour.startswith('#'):
            tokens[name] = colour
    return tokens


def _json_pairs(data, prefix: str) -> Iterator[Tuple[str, object]]:
    if not isinstance(data, dict):
        return
    for key, value in data.items():
        name = '{}-{}'.format(prefix, key) if prefix else str(key)
        if isinstance(value, dict) and '$value' in value:
            yield name, value['$value']
        elif isinstance(value, dict):
            yield from _json_pairs(value, name)
        else:
            yield name, value


def literals_in_css(text: str) -> Iterator[str]:
    """Every colour literal written in CSS text, as written."""
    for match in LITERAL_IN_CSS.finditer(CSS_COMMENT.sub('', text)):
        yield match.group(0)


def overprint_token(first: str, second: str) -> str:
    """Opaque RGB multiply token for an explicitly drawn fallback intersection (not a third ink)."""
    pair = (normalize(first), normalize(second))
    if any(value is None or not value.startswith('#') or len(value) != 7 for value in pair):
        raise Refused('overprint needs two opaque RGB token colours')
    a, b = str(pair[0]), str(pair[1])
    return '#' + ''.join('{:02x}'.format(round(int(a[i:i+2], 16) * int(b[i:i+2], 16) / 255))
                         for i in (1, 3, 5))
