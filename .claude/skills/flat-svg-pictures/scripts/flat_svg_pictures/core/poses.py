"""Poses of a moving part in its own px (turned about a pivot, shifted, mirrored) and the strokes of a part that
rocks or slides back and forth; shared by part reactions and ambient loops. Pure."""
from __future__ import annotations

import math
import re
from typing import Callable, List, Sequence, Tuple

from .errors import Refused

NAME = re.compile(r'^[a-z][a-z0-9]*(-[a-z0-9]+)*$')  # ids and plan names: they prefix CSS classes
MAX_COUNT = 12  # swings of one oscillation: with rest, start and end stops it fits the 16 keyframe stops


def finite(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def number(row: dict, key: str, default: float, where: str) -> float:
    value = row.get(key, default)
    if not finite(value):
        raise Refused('{}: {} must be a finite number'.format(where, key))
    return float(value)


def origin(row: dict, kind: str, where: str) -> Tuple[float, float]:
    value = row.get('origin')
    if not isinstance(value, list) or len(value) != 2 or not all(finite(item) for item in value):
        raise Refused('{}: {} needs origin [x, y], the pivot in the part\'s own px'.format(where, kind))
    return float(value[0]), float(value[1])


def count(row: dict, where: str) -> int:
    value = row.get('count', 2)
    if type(value) is not int or not 1 <= value <= MAX_COUNT:
        raise Refused('{}: count is a whole number of swings, 1 to {}'.format(where, MAX_COUNT))
    return value


def pivoted(point: Sequence[float], body: str) -> str:
    x, y = point
    return 'translate({:g}px, {:g}px) {} translate({:g}px, {:g}px)'.format(x, y, body, -x + 0.0, -y + 0.0)


def turned(point: Sequence[float], degrees: float) -> str:
    return pivoted(point, 'rotate({:g}deg)'.format(degrees + 0.0))


def shifted(dx: float, dy: float) -> str:
    return 'translate({:g}px, {:g}px)'.format(dx + 0.0, dy + 0.0)


def mirrored(point: Sequence[float], flipped: bool) -> str:
    return pivoted(point, 'scale({}, 1)'.format(-1 if flipped else 1))


def oscillation(side: Callable[[float], str], swings: int, move: float) -> List[Tuple[float, str]]:
    """(seconds, pose) strokes of `swings` swings to alternate sides (+1, -1, ...), then one back to rest (0)."""
    return [(move, side(1.0 if n % 2 == 0 else -1.0)) for n in range(swings)] + [(move, side(0.0))]
