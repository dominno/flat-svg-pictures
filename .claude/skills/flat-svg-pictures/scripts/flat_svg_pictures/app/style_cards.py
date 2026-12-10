"""Read a style card and its sibling palette through existing ports."""

import posixpath
from dataclasses import dataclass
from typing import Dict

from ..core import style_card
from ..port import files, tokens


@dataclass(frozen=True)
class LoadedStyle:
    card: style_card.StyleCard
    palette: Dict[str, str]


def load(path: str) -> LoadedStyle:
    card = style_card.parse(files.use().read_text(path))
    palette = tokens.use().load(posixpath.join(posixpath.dirname(path), card.tokens))
    return LoadedStyle(card, palette)
