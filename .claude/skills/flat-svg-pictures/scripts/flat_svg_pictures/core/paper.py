"""Deterministic paper marks: discrete dots or stepped polygons, never physical ink or fibre simulation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from . import colors
from .errors import Refused
from .markup import escape

KINDS = ('grain', 'halftone-bands', 'fibres')
MAX_MARKS = 384
MAX_SIDE = 16384


@dataclass
class Generator:
    """Specified 32-bit LCG; no process-global state or dependency on Python's random implementation."""
    state: int

    def below(self, bound: int) -> int:
        self.state = (1664525 * self.state + 1013904223) & 0xffffffff
        return self.state * bound >> 32


def validate(seed: int, w: int, h: int, kind: str, tone: str) -> str:
    if type(seed) is not int:
        raise Refused('seed must be an integer')
    if any(type(n) is not int or not 1 <= n <= MAX_SIDE for n in (w, h)):
        raise Refused('paper w and h must be integers from 1 to {}'.format(MAX_SIDE))
    if kind not in KINDS:
        raise Refused('paper kind must be {}'.format(', '.join(KINDS)))
    colour = colors.normalize(tone)
    if colour is None or len(colour) != 7 or not colour.startswith('#'):
        raise Refused('paper-tone must be an opaque hex or rgb token colour')
    return colour


def group(seed: int, w: int, h: int, kind: str, tone: str) -> str:
    """A reusable paper group: one inherited literal colour, resolved from the paper-tone token by the app."""
    colour = validate(seed, w, h, kind, tone)
    rng = Generator(seed & 0xffffffff)
    count = min(MAX_MARKS, max(1, w * h // 256))
    marks = _bands(rng, w, h, count) if kind == 'halftone-bands' else _polygons(rng, w, h, count, kind)
    return ('<g class="paper" data-paper="{}" data-seed="{}" data-tone="paper-tone" fill="{}">\n{}\n</g>'
            .format(escape(kind), seed, colour, '\n'.join(marks)))


def render(seed: int, w: int, h: int, kind: str, tone: str) -> str:
    marks = group(seed, w, h, kind, tone)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="{0}" height="{1}" viewBox="0 0 {0} {1}" '
            'role="img">\n<title>Paper {2}</title>\n{3}\n</svg>\n'.format(w, h, kind, marks))


def _polygons(rng: Generator, w: int, h: int, count: int, kind: str) -> List[str]:
    marks = []
    for _ in range(count):
        x, y = rng.below(w), rng.below(h)
        dx = 1 + rng.below(3 if kind == 'grain' else 16)
        dy = 1 + rng.below(3)
        right, bottom = min(w, x + dx), min(h, y + dy)
        mid = min(right, x + max(1, dx // 2))
        points = ((x, y), (mid, y), (mid, min(bottom, y + 1)), (right, min(bottom, y + 1)),
                  (right, bottom), (x, bottom))
        marks.append('<polygon points="{}"/>'.format(' '.join('{},{}'.format(a, b) for a, b in points)))
    return marks


def _bands(rng: Generator, w: int, h: int, count: int) -> List[str]:
    marks = []
    columns = min(24, max(1, w // 4))
    rows = (count + columns - 1) // columns
    for index in range(count):
        column, row = index % columns, index // columns
        # Quarter-pixel steps; every dot stays inside the canvas, including on a 1px canvas.
        x = (column + 0.5) * w / columns
        y = (row + 0.5) * h / rows
        radius = min((1 + (row % 4) + rng.below(2)) / 4, w / columns / 2, h / rows / 2)
        marks.append('<circle cx="{:.4f}" cy="{:.4f}" r="{:.4f}"/>'.format(x, y, radius))
    return marks
