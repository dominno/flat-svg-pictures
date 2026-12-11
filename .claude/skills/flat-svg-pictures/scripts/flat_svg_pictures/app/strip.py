"""Use case: ordered frames on the existing contact-sheet page."""
from __future__ import annotations

from typing import Sequence
from .sheet import SheetResult
from ..core import frames, sheet
from ..core.errors import Refused
from ..port import files


def run(paths: Sequence[str], sources: Sequence[str], out: str, title: str) -> SheetResult:
    if not paths or len(paths) != len(sources):
        raise Refused('strip needs at least one frame and one relative source per frame')
    cards = []
    for index, (path, src) in enumerate(zip(paths, sources)):
        width, height = frames.png_size(files.use().read_bytes(path))
        cards.append(sheet.Card(src, '{:04d} {}'.format(index, src), width, height, ''))
    files.use().write_text(out, sheet.render(title, cards))
    return SheetResult(out, len(cards))
