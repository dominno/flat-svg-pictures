"""Use case: sheet. An HTML contact sheet of every SVG under a folder."""
from __future__ import annotations

import posixpath
from dataclasses import dataclass

from ..core import sheet as page
from ..core import svg
from ..core.errors import Failed, Refused
from ..port import files


@dataclass(frozen=True)
class SheetResult:
    out: str
    pictures: int


def run(folder: str, out: str, prefix: str, title: str) -> SheetResult:
    """prefix: the folder as seen from the sheet's own folder ('' when the sheet sits in it)."""
    store = files.use()
    paths = store.list_files(folder, ('*.svg',))
    if not paths:
        raise Failed('no .svg file under {}: no sheet written'.format(folder))
    cards = [_card(folder, path, prefix) for path in paths]
    store.write_text(out, page.render(title, cards))
    return SheetResult(out, len(cards))


def _card(folder: str, path: str, prefix: str) -> page.Card:
    src = posixpath.join(prefix, path) if prefix else path
    try:
        root = svg.parse(files.use().read_text(posixpath.join(folder, path)))
    except Refused as problem:
        return page.Card(src, path, 64, 64, str(problem))
    width, height = svg.number(root.attrs.get('width'), 64), svg.number(root.attrs.get('height'), 64)
    return page.Card(src, path, width, height, '')
