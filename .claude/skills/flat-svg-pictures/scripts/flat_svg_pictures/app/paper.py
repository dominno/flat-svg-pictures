"""Write generated paper using only the file and token ports."""
from __future__ import annotations

from ..core import paper
from ..core.errors import Refused
from ..port import files, tokens


def run(seed: int, w: int, h: int, kind: str, out: str, tokens_path: str) -> str:
    palette = tokens.use().load(tokens_path)
    if 'paper-tone' not in palette:
        raise Refused('tokens must define paper-tone for generated paper')
    rendered = paper.render(seed, w, h, kind, palette['paper-tone'])
    if files.use().exists(out):
        raise Refused('{} exists: choose a new paper output'.format(out))
    files.use().write_text(out, rendered)
    return out
