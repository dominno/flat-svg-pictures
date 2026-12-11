"""Finite polylines and Bezier segments sampled by arc distance. Pure geometry for ink."""
from __future__ import annotations

import math
from typing import List, Tuple

from .errors import Refused

Point = Tuple[float, float]
MAX_POINTS = 20000


def number(value, key: str) -> float:
    if type(value) not in (int, float):
        raise Refused('{}: expected a finite number'.format(key))
    try:
        result = float(value)
    except OverflowError:
        raise Refused('{}: expected a finite number'.format(key))
    if not math.isfinite(result):
        raise Refused('{}: expected a finite number'.format(key))
    return result


def point(value) -> Point:
    if not isinstance(value, list) or len(value) != 2:
        raise Refused('point: expected [x, y]')
    result = number(value[0], 'x'), number(value[1], 'y')
    if max(abs(coordinate) for coordinate in result) > 1000000:
        raise Refused('point: coordinates must be within +/-1000000')
    return result


def flag(row: dict, key: str, default: bool) -> bool:
    value = row.get(key, default)
    if type(value) is not bool:
        raise Refused('{}: expected true or false'.format(key))
    return value


def source(row: dict) -> List[Point]:
    if 'points' in row:
        if 'segments' in row or 'start' in row:
            raise Refused('use points or start and segments, not both')
        values = row['points']
        if not isinstance(values, list) or not 2 <= len(values) <= 1000:
            raise Refused('points: expected 2 to 1000 [x, y] pairs')
        return [point(value) for value in values]
    current = point(row.get('start'))
    rows = row.get('segments')
    if not isinstance(rows, list) or not 1 <= len(rows) <= 1000:
        raise Refused('segments: expected 1 to 1000 L, Q or C segments')
    points = [current]
    for segment in rows:
        controls = _controls(segment, current)
        size = sum(math.dist(a, b) for a, b in zip(controls, controls[1:]))
        count = max(2, math.ceil(size / 2))
        if count + len(points) > MAX_POINTS:
            raise Refused('stroke has too many samples; shorten the geometry')
        points.extend(_bezier(controls, index / count) for index in range(1, count + 1))
        current = controls[-1]
    return points


def _controls(row, current: Point) -> List[Point]:
    if not isinstance(row, dict) or row.get('type') not in ('L', 'Q', 'C'):
        raise Refused('segment: expected type L, Q or C')
    names = {'L': ('to',), 'Q': ('control', 'to'), 'C': ('control1', 'control2', 'to')}[row['type']]
    if set(row) != {'type', *names}:
        raise Refused('segment {}: expected {}'.format(row['type'], ', '.join(names)))
    return [current] + [point(row[name]) for name in names]


def _bezier(controls: List[Point], t: float) -> Point:
    values = controls
    while len(values) > 1:
        values = [(a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t)
                  for a, b in zip(values, values[1:])]
    return values[0]


def sample(points: List[Point], closed: bool, width: float) -> List[Point]:
    clean = [points[0]]
    for value in points[1:]:
        if value != clean[-1]:
            clean.append(value)
    if closed and clean[-1] != clean[0]:
        clean.append(clean[0])
    lengths = [math.dist(a, b) for a, b in zip(clean, clean[1:])]
    total = sum(lengths)
    if total < 0.01:
        raise Refused('stroke needs a nonzero length')
    count = max(2, math.ceil(total / 2))
    if count > MAX_POINTS:
        raise Refused('stroke has too many samples; shorten the geometry')
    result, leg, before = [], 0, 0.0
    for index in range(count + 1):
        at = total * index / count
        while leg < len(lengths) - 1 and at > before + lengths[leg]:
            before += lengths[leg]
            leg += 1
        t = (at - before) / lengths[leg]
        a, b = clean[leg], clean[leg + 1]
        result.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    if closed:
        # Continue along the opening edge, rather than a Z that would create a straight seam.
        result += prefix(result, min(width * 2, total * 0.08))[1:]
    return result


def prefix(points: List[Point], length: float) -> List[Point]:
    result, remaining = [points[0]], length
    for a, b in zip(points, points[1:]):
        size = math.dist(a, b)
        if size > remaining:
            t = remaining / size
            result.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            break
        result.append(b)
        remaining -= size
    return result
