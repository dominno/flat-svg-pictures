"""Seeded ink paths: distance-based normal wobble, fine tremor and pack width classes. Pure."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from decimal import Decimal
from typing import List, Tuple

from .errors import Refused
from .stroke_geometry import Point, flag, number, prefix, sample, source
from .stylepack import StylePack

ID = re.compile(r'^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$')


@dataclass
class _Noise:
    state: int

    def next(self) -> float:
        # Explicit 32-bit LCG; neither Python's random module nor a process-salted hash.
        self.state = (1664525 * self.state + 1013904223) & 0xffffffff
        return self.state / 4294967296


def render(spec: dict, pack: StylePack) -> str:
    """An SVG fragment. The surrounding group supplies its token-coloured stroke paint."""
    if pack.family != 'ink' or 'stroke' not in pack.allow or not pack.weights:
        raise Refused('stroke needs an ink pack with allow stroke and nonempty weights')
    if set(spec) - {'style', 'seed', 'weight', 'strokes'}:
        raise Refused('stroke spec: unknown key')
    seed = spec.get('seed', 0)
    if type(seed) is not int or not 0 <= seed <= 0xffffffff:
        raise Refused('seed: expected an integer from 0 to 4294967295')
    rows = spec.get('strokes')
    if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
        raise Refused('strokes: expected 1 to 100 objects')
    noise, paths, ids = _Noise(seed), [], set()
    for row in rows:
        if not isinstance(row, dict):
            raise Refused('stroke: expected an object')
        name = row.get('id', '')
        if not isinstance(name, str) or not ID.fullmatch(name):
            raise Refused('stroke id: expected lowercase words joined by hyphens')
        if name in ids:
            raise Refused('stroke ids must be unique, including generated -start and -echo ids')
        generated = _paths(row, spec.get('weight'), pack.weights, noise)
        for path_id, path in generated:
            if path_id in ids:
                raise Refused('stroke ids must be unique, including generated -start and -echo ids')
            ids.add(path_id)
            paths.append(path)
    return '\n'.join(paths) + '\n'


def _paths(row: dict, default, weights: Tuple[float, ...], noise: _Noise) -> List[Tuple[str, str]]:
    if set(row) - {'id', 'points', 'start', 'segments', 'closed', 'weight', 'second_pass', 'pressure'}:
        raise Refused('stroke {}: unknown key'.format(row['id']))
    weight = number(row.get('weight', default), 'weight')
    if weight not in weights:
        raise Refused('weight: choose one of the pack widths {}'.format(weights))
    pressure = flag(row, 'pressure', True)
    second = flag(row, 'second_pass', False)
    wider, thinner = sorted(w for w in weights if w > weight), sorted(w for w in weights if w < weight)
    if pressure and not wider:
        raise Refused('pressure needs a wider pack width; choose a lighter weight or set pressure false')
    if second and not thinner:
        raise Refused('second_pass needs a thinner pack width')
    points = sample(source(row), flag(row, 'closed', False), weight)
    main = _wobble(points, weight, noise)
    name = row['id']
    result = [(name, _path(name, '', main, weight))]
    if pressure:
        start = prefix(main, min(weight * 3, sum(math.dist(a, b) for a, b in zip(main, main[1:])) * 0.12))
        result.append((name + '-start', _path(name + '-start', name, start, wider[0])))
    if second:
        result.append((name + '-echo', _path(name + '-echo', name, _wobble(points, weight * 0.6, noise), thinner[-1])))
    return result


def _wobble(points: List[Point], weight: float, noise: _Noise) -> List[Point]:
    phases = [noise.next() * math.tau for _ in range(3)]
    result, distance = [], 0.0
    for index, (x, y) in enumerate(points):
        a, b = points[max(0, index - 1)], points[min(len(points) - 1, index + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        size = math.hypot(dx, dy) or 1
        if index:
            distance += math.dist(points[index - 1], points[index])
        wave = (0.32 * math.sin(distance / 23 + phases[0]) + 0.16 * math.sin(distance / 41 + phases[1])
                + 0.065 * math.sin(distance / 2.7 + phases[2])) * weight
        result.append((x - dy / size * wave, y + dx / size * wave))
    return result


def _path(name: str, owner: str, points: List[Point], weight: float) -> str:
    data = ' '.join('{}{} {}'.format('M' if index == 0 else 'L', _fmt(x), _fmt(y))
                    for index, (x, y) in enumerate(points))
    linked = ' data-ink-owner="{}"'.format(owner) if owner else ''
    return ('<path id="{}"{} d="{}" pathLength="1" fill="none" stroke-width="{}" '
            'stroke-linecap="round" stroke-linejoin="round"/>').format(name, linked, data, _width(weight))


def _width(value: float) -> str:
    # Preserve the selected class exactly, including widths smaller than 1e-6 (SVG px source check).
    text = format(Decimal(str(value)), 'f')
    return text.rstrip('0').rstrip('.') if '.' in text else text


def _fmt(value: float) -> str:
    text = '{:.3f}'.format(value).rstrip('0').rstrip('.')
    return '0' if text == '-0' else text
