"""Bounded convex ink geometry, in scene pixels. Unsupported geometry is never silently skipped."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Iterator, Tuple

from . import svg
from .errors import Refused

Point = Tuple[float, float]
NUMBER = r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'
TRANSLATE = re.compile(r'^translate\(\s*(' + NUMBER + r')(?:[\s,]+(' + NUMBER + r'))?\s*\)$')


@dataclass(frozen=True)
class Polygon:
    points: Tuple[Point, ...]
    bounds: Tuple[float, float, float, float]


def translation(value: str) -> Point:
    match = TRANSLATE.fullmatch(value.strip())
    if not match:
        raise Refused('use one explicit translate(x y), in px, with no other transforms')
    pair = float(match[1]), float(match[2] or 0)
    if not all(math.isfinite(n) for n in pair):
        raise Refused('translation must be finite')
    return pair


def number(element: svg.Element, key: str, default: str = '0') -> float:
    value = element.attrs.get(key, default)
    if not re.fullmatch(NUMBER, value.strip()) or not math.isfinite(float(value)):
        raise Refused('{} must be a finite unitless number'.format(key))
    return float(value)


def polygon(element: svg.Element, offset: Point) -> Polygon:
    if element.tag == 'polygon':
        text = element.attrs.get('points', '')
        if re.sub(NUMBER + r'|[\s,]+', '', text):
            raise Refused('polygon points must be finite x,y pairs')
        values = [float(n) for n in re.findall(NUMBER, text)]
        if len(values) % 2 or not 6 <= len(values) <= 128:
            raise Refused('polygon needs 3 to 64 points')
        points = tuple(zip(values[::2], values[1::2]))
    elif element.tag == 'rect':
        x, y = number(element, 'x'), number(element, 'y')
        w, h = number(element, 'width'), number(element, 'height')
        if w <= 0 or h <= 0:
            raise Refused('rectangle dimensions must be positive')
        points = ((x, y), (x + w, y), (x + w, y + h), (x, y + h))
    elif element.tag in ('circle', 'ellipse'):
        x, y = number(element, 'cx'), number(element, 'cy')
        rx = number(element, 'r' if element.tag == 'circle' else 'rx')
        ry = rx if element.tag == 'circle' else number(element, 'ry')
        if min(rx, ry) <= 0:
            raise Refused('dot radii must be positive')
        points = tuple((x + rx * math.cos(i * math.pi / 16) / math.cos(math.pi / 32),
                        y + ry * math.sin(i * math.pi / 16) / math.cos(math.pi / 32))
                       for i in range(32))
    else:
        raise Refused('plate geometry supports convex polygons, rect, circle and ellipse; got <{}>'.format(
            element.tag))
    unique = tuple(p for i, p in enumerate(points) if p != points[i - 1])
    shifted = tuple((x + offset[0], y + offset[1]) for x, y in unique)
    if not all(math.isfinite(v) and abs(v) <= 1e7 for point in shifted for v in point):
        raise Refused('plate coordinates must be finite and within 10000000 px')
    _convex(shifted)
    xs, ys = zip(*shifted)
    return Polygon(shifted, (min(xs), min(ys), max(xs), max(ys)))


def _cross(a: Point, b: Point, c: Point) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _convex(points: Tuple[Point, ...]) -> None:
    # All vertices must lie on the same side of each edge (also rejects self-crossing stars).
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in edges(points))
    if abs(area) < 1e-9:
        raise Refused('plate polygon must have positive area')
    for a, b in edges(points):
        if any(_cross(a, b, p) * area < -1e-9 for p in points):
            raise Refused('split concave or self-crossing polygons into convex pieces')


def edges(points: Tuple[Point, ...]) -> Iterator[Tuple[Point, Point]]:
    return iter(zip(points, points[1:] + points[:1]))


def contains(shape: Polygon, point: Point) -> bool:
    x, y = point
    left, top, right, bottom = shape.bounds
    if not (left < x < right and top < y < bottom):
        return False
    turns = [_cross(a, b, point) for a, b in edges(shape.points)]
    return all(v > 1e-9 for v in turns) or all(v < -1e-9 for v in turns)


def overlaps(a: Polygon, b: Polygon) -> bool:
    """Separating axes: positive-area intersection of convex polygons; touching edges are allowed."""
    for shape in (a, b):
        for start, end in edges(shape.points):
            axis = start[1] - end[1], end[0] - start[0]
            if axis == (0, 0):
                continue
            first = [x * axis[0] + y * axis[1] for x, y in a.points]
            second = [x * axis[0] + y * axis[1] for x, y in b.points]
            if min(max(first), max(second)) - max(min(first), min(second)) <= 1e-9:
                return False
    return True


def samples(shape: Polygon) -> Iterator[Point]:
    left, top, right, bottom = shape.bounds
    for row in range(16):
        for column in range(16):
            yield left + (column + 0.5) * (right - left) / 16, top + (row + 0.5) * (bottom - top) / 16
