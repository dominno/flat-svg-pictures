"""Camera poses and bounded reciprocal-zoom sampling, serialized as portable transform CSS."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from typing import List, Tuple

from . import config, css
from .errors import Refused

MOVES = ('hold', 'push', 'pull', 'pan', 'ride', 'return', 'full-view')


@dataclass(frozen=True)
class Key:
    t: float
    x: float
    y: float
    zoom: float
    move: str = ''

    @property
    def pose(self) -> Tuple[float, float, float]:
        return self.x, self.y, self.zoom


def parse(rows, duration: float) -> List[Key]:
    if not isinstance(rows, list) or not 1 <= len(rows) <= config.MAX_STOPS:
        raise Refused('camera: give 1 to {} keys'.format(config.MAX_STOPS))
    keys: List[Key] = []
    for row in rows:
        if not isinstance(row, dict) or set(row) - {'t', 'x', 'y', 'zoom', 'move'}:
            raise Refused('camera: each key needs t, x, y, zoom and optionally move')
        values = [_number(row.get(name), name) for name in ('t', 'x', 'y', 'zoom')]
        key = Key(values[0], values[1], values[2], values[3], row.get('move', ''))
        if not isinstance(key.move, str) or (key.move and key.move not in MOVES):
            raise Refused('camera.move: expected one of ' + ', '.join(MOVES))
        if not 0 <= key.t <= duration or key.zoom <= 0 or not math.isfinite(1 / key.zoom):
            raise Refused('camera: need 0 <= t <= duration and positive zoom with a finite reciprocal')
        if max(abs(key.x), abs(key.y)) > 1e6 or not 1e-6 <= key.zoom <= 1e6:
            raise Refused('camera: coordinates within +/-1000000 and zoom between 0.000001 and 1000000')
        if keys and key.t <= keys[-1].t:
            raise Refused('camera: times must be strictly increasing')
        if keys and key.pose != keys[-1].pose and key.t - keys[-1].t < config.MIN_STROKE - 1e-9:
            raise Refused('camera: a move needs at least 1/3 s')
        _moves(keys, key)  # Validate semantic annotations before any output is written.
        keys.append(key)
    return keys


def _number(value, name: str) -> float:
    if type(value) not in (int, float):
        raise Refused('camera.{}: expected a finite number'.format(name))
    try:
        result = float(value)
    except OverflowError:
        raise Refused('camera.{}: expected a finite number'.format(name))
    if not math.isfinite(result):
        raise Refused('camera.{}: expected a finite number'.format(name))
    return result


def _moves(previous: List[Key], key: Key) -> Tuple[str, ...]:
    inferred: Tuple[str, ...]
    if not previous:
        inferred = ('hold',)
    elif key.pose == previous[-1].pose:
        inferred = ('hold',)
    elif key.pose == (0, 0, 1):
        inferred = ('full-view',)
    elif key.pose in [item.pose for item in previous[:-1]]:
        inferred = ('return',)
    else:
        before = previous[-1]
        inferred = tuple(move for move, condition in (
            ('push', key.zoom > before.zoom), ('pull', key.zoom < before.zoom),
            ('pan', (key.x, key.y) != (before.x, before.y))) if condition)
    if not key.move:
        return inferred
    if (key.move in inferred and len(inferred) == 1) or (key.move == 'ride' and inferred == ('pan',)):
        return (key.move,)
    raise Refused('camera.move: {} does not describe this key'.format(key.move))


def moves(keys: List[Key]) -> Tuple[str, ...]:
    used = {move for index, key in enumerate(keys) for move in _moves(keys[:index], key)
            if index or len(keys) == 1 or key.move}
    return tuple(move for move in MOVES if move in used)


def _transform(key: Key) -> str:
    return 'transform: translate({:.12g}px, {:.12g}px) scale({:.12g})'.format(key.x, key.y, key.zoom)


def _counts(keys: List[Key]) -> List[int]:
    counts = [1] * (len(keys) - 1)
    # Reserve boundary holds, then spend the remaining stops on the widest zoom intervals.
    remaining = config.MAX_STOPS - len(keys)
    while remaining > 0:
        choices = [i for i, (a, b) in enumerate(zip(keys, keys[1:]))
                   if a.zoom != b.zoom and counts[i] < 4
                   and (b.t - a.t) / (counts[i] + 1) >= config.MIN_STROKE + 1e-6]
        if not choices:
            break
        index = max(choices, key=lambda i: abs(math.log(keys[i + 1].zoom) - math.log(keys[i].zoom)) / counts[i])
        counts[index] += 1
        remaining -= 1
    return counts


def _pose(a: Key, b: Key, u: float) -> Key:
    eased = u * u * (3 - 2 * u)
    z = 1 / ((1 - eased) / a.zoom + eased / b.zoom)
    return Key(a.t + (b.t - a.t) * u, (1 - eased) * a.x + eased * b.x,
               (1 - eased) * a.y + eased * b.y, z)


def _slope(a: Key, b: Key, u: float) -> float:
    derivative = 6 * u * (1 - u)
    if math.isclose(a.zoom, b.zoom, rel_tol=1e-9):
        return derivative
    z = _pose(a, b, u).zoom
    return z * z * (1 / a.zoom - 1 / b.zoom) * derivative


def _timing(a: Key, b: Key, lo: float, hi: float) -> str:
    before, after = _pose(a, b, lo), _pose(a, b, hi)
    delta = (hi * hi * (3 - 2 * hi) - lo * lo * (3 - 2 * lo) if math.isclose(a.zoom, b.zoom, rel_tol=1e-9)
             else after.zoom - before.zoom)
    first = _slope(a, b, lo) * (hi - lo) / delta / 3
    last = 1 - _slope(a, b, hi) * (hi - lo) / delta / 3
    return 'animation-timing-function: cubic-bezier(0.333333333333, {:.12g}, 0.666666666667, {:.12g})'.format(
        first, last)


def frames(keys: List[Key], duration: float) -> List[css.Stop]:
    padded = list(keys)
    if keys[0].t > 0:
        padded.insert(0, Key(0, *keys[0].pose))
    if keys[-1].t < duration:
        padded.append(Key(duration, *keys[-1].pose))
    if len(padded) > config.MAX_STOPS:
        raise Refused('camera: boundary holds exceed the {} stop limit'.format(config.MAX_STOPS))
    stops = []
    for a, b, count in zip(padded, padded[1:], _counts(padded)):
        for index in range(count):
            lo, hi = index / count, (index + 1) / count
            pose = _pose(a, b, lo)
            timing = _timing(a, b, lo, hi) if a.pose != b.pose else 'animation-timing-function: ease-in-out'
            stops.append(css.Stop(pose.t / duration * 100, _transform(pose) + '; ' + timing))
    stops.append(css.Stop(100, _transform(padded[-1]) + '; animation-timing-function: ease-in-out'))
    return stops


def stylesheet(name: str, keys: List[Key], duration: float) -> str:
    rows = [dict(t=k.t, x=k.x, y=k.y, zoom=k.zoom, **({'move': k.move} if k.move else {})) for k in keys]
    marker = '/* camera:{} {} */'.format(name, json.dumps(rows, separators=(',', ':'), allow_nan=False))
    rule = ('.{0}-camera {{ {1}; transform-box: view-box; transform-origin: 0 0; '
            'animation: {0}-camera {2:.17g}s ease-in-out both }}').format(name, _transform(keys[0]), duration)
    block = '@keyframes {}-camera {{ {} }}'.format(name, ' '.join(
        '{:.12g}% {{ {} }}'.format(stop.at, stop.declarations) for stop in frames(keys, duration)))
    reduced = ('@media (prefers-reduced-motion: reduce) {{ .{}-camera {{ animation: none !important }} }}').format(name)
    return '\n'.join((marker, rule, block, reduced))
