"""capture: what to screenshot, checked before a browser starts. Pure."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .errors import Refused

MAX_SIDE, MAX_SCALE = 4096, 4


@dataclass(frozen=True)
class Shot:
    source: str  # an .svg or .html file
    out: str  # the .png to write
    width: int  # viewport in CSS px
    height: int
    scale: float  # device pixels per CSS px (2 = a 2x picture)
    at: float  # seconds into the animations; every animation is paused there
    reduced_motion: bool


def plan(source: str, out: str, size: Optional[tuple], scale: float, at: float, reduced_motion: bool) -> Shot:
    """A checked Shot; size is (width, height) in CSS px."""
    if not source.lower().endswith(('.svg', '.html', '.htm')):
        raise Refused('capture takes an .svg or .html file, not {}'.format(source))
    if not out.lower().endswith('.png'):
        raise Refused('the output must be a .png file')
    if size is None or not (0 < size[0] <= MAX_SIDE and 0 < size[1] <= MAX_SIDE):
        raise Refused('give a size of 1 to {} px (--width and --height, or width and height on the <svg>)'.format(
            MAX_SIDE))
    if not 0 < scale <= MAX_SCALE:
        raise Refused('scale must be above 0 and at most {}'.format(MAX_SCALE))
    if at < 0:
        raise Refused('--at is a time in seconds, 0 or more')
    return Shot(source, out, int(round(size[0])), int(round(size[1])), scale, at, reduced_motion)
