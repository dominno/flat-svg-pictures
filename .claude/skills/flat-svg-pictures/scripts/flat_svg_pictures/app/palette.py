"""Use case: palette. Load a token file through the tokens port and check its material and sign distances."""
from __future__ import annotations

from ..core import palette
from ..port import tokens


def run(path: str, minimum: float) -> palette.PaletteReport:
    return palette.check(tokens.use().load(path), minimum)
