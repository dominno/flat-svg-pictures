"""Read an iso scene and tokens through ports, write a reusable SVG fragment."""
from __future__ import annotations

from ..core import iso
from ..port import files, tokens


def run(scene: str, out: str, token_path: str) -> str:
    text = iso.render(iso.parse(files.use().read_text(scene)), tokens.use().load(token_path))
    files.use().write_text(out, text)
    return out
