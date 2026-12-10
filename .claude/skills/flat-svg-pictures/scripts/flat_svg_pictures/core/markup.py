"""Escaping for text written into SVG and HTML. Pure."""
from __future__ import annotations


def escape(text: str, quote: bool = True) -> str:
    """text safe inside an element (and, with quote, inside a double-quoted attribute)."""
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return text.replace('"', '&quot;') if quote else text
