"""capture: what to screenshot, checked before a browser starts. Pure."""
from __future__ import annotations

import math
from decimal import Decimal, DecimalException
from dataclasses import dataclass
from typing import List, Optional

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
    if not math.isfinite(scale) or not 0 < scale <= MAX_SCALE:
        raise Refused('scale must be above 0 and at most {}'.format(MAX_SCALE))
    if not math.isfinite(at) or at < 0:
        raise Refused('--at is a time in seconds, 0 or more')
    return Shot(source, out, int(round(size[0])), int(round(size[1])), scale, at, reduced_motion)


def range_times(value: str) -> List[float]:
    """Inclusive grid, without float accumulation; at most 1000 frames per request."""
    try:
        start, end, step = (Decimal(part) for part in value.split(':'))
    except (ValueError, DecimalException):
        raise Refused('--range needs start:end:step in seconds')
    if not all(number.is_finite() for number in (start, end, step)):
        raise Refused('--range times must be finite')
    if start < 0 or end < start or step <= 0:
        raise Refused('--range needs 0 <= start <= end and step > 0')
    if not all(math.isfinite(float(value)) for value in (start, end, step)):
        raise Refused('--range times must fit finite seconds')
    try:
        intervals = (end - start) // step
    except DecimalException:
        raise Refused('--range step is too small for this interval')
    if intervals >= 1000:
        raise Refused('--range allows at most 1000 frames')
    count = int(intervals) + 1
    times = [float(start + index * step) for index in range(count)]
    if not all(math.isfinite(at) for at in times) or any(b <= a for a,b in zip(times,times[1:])):
        raise Refused('--range times must be finite and distinct at browser precision')
    return times


def series(source: str, out: str, size: Optional[tuple], scale: float, value: str,
           reduced_motion: bool) -> List[Shot]:
    """Numbered names preserve time order even when passed to strip by a shell glob."""
    times = range_times(value)
    plan(source, out, size, scale, times[0], reduced_motion)
    return [plan(source, '{}-{:04d}.png'.format(out[:-4], index), size, scale, at, reduced_motion)
            for index, at in enumerate(times)]
