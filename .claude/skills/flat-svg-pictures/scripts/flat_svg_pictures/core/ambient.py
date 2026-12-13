"""Ambient loops of a timeline: parts that move all the time, independently of the token (class
<name>-ambient-<id>): a turn (whole turns, linear, or back and forth), a sweep, a swing, or a sequence of poses.
Each loop has its own period, which must divide the timeline duration so the whole view repeats seamlessly; every
stroke is at least 1/3 s and eased (linear only for whole turns); the still pose is the pose at `still`. Pure."""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import List, Optional, Sequence, Tuple

from . import config, poses
from .errors import Refused

KINDS = ('turn', 'sweep', 'swing', 'sequence')
COMMON = {'id', 'kind', 'period', 'still'}
OWN = {'turn': {'origin', 'angle', 'move', 'at'}, 'sweep': {'dx', 'dy', 'count', 'move', 'at'},
       'swing': {'origin', 'angle', 'count', 'move', 'at'}, 'sequence': {'origin', 'poses'}}
POSE_KEYS = {'t', 'rotate', 'scale', 'dx', 'dy', 'opacity', 'origin'}


@dataclass(frozen=True)
class Pose:
    """A pose in the part's own px: shifted by dx, dy, turned and scaled about the origin; opacity None: untouched."""
    dx: float = 0.0
    dy: float = 0.0
    rotate: float = 0.0
    sx: float = 1.0
    sy: float = 1.0
    ox: float = 0.0
    oy: float = 0.0
    opacity: Optional[float] = None


@dataclass(frozen=True)
class Loop:
    id: str
    period: float
    linear: bool  # whole turns only
    points: Tuple[Tuple[float, Pose], ...]  # (seconds into the period, pose), from 0 to the period
    still: Pose


def parse(rows, duration: float) -> List[Loop]:
    """The ambient loops of a looping timeline of `duration` seconds."""
    if not isinstance(rows, list) or not 1 <= len(rows) <= config.MAX_KEYFRAMES:
        raise Refused('ambient: give 1 to {} rows of id, kind, period and its parameters'.format(
            config.MAX_KEYFRAMES))
    loops = [_loop(row, duration) for row in rows]
    if len({loop.id for loop in loops}) != len(loops):
        raise Refused('ambient ids must be unique')
    return loops


def _loop(row, duration: float) -> Loop:
    if not isinstance(row, dict) or not poses.NAME.fullmatch(str(row.get('id', ''))):
        raise Refused('ambient: each row is an object with an id of lowercase words with hyphens')
    where, kind = 'ambient ' + str(row['id']), row.get('kind')
    if kind not in KINDS:
        raise Refused('{}: kind is one of {}'.format(where, ', '.join(KINDS)))
    unknown = sorted(set(row) - COMMON - OWN[str(kind)])
    if unknown:
        raise Refused('{}: unknown parameter {} for kind {}'.format(where, ', '.join(unknown), kind))
    period = poses.number(row, 'period', 0, where)
    laps = duration / period if period > 0 else 0
    if not 0 < period <= duration or abs(laps - round(laps)) > 1e-6:
        raise Refused('{}: period {:g} s does not divide the duration {:g} s; give a period that goes into it a '
                      'whole number of times, so the view loops without a seam'.format(where, period, duration))
    points = _sequence(row, period, where) if kind == 'sequence' else _oscillating(row, str(kind), period, where)
    _check_rate(points, where)
    still_at = poses.number(row, 'still', 0, where)
    if not 0 <= still_at <= period:
        raise Refused('{}: still is the moment of the still pose, 0 to the period {:g} s'.format(where, period))
    linear = kind == 'turn' and abs(poses.number(row, 'angle', 360, where)) == 360
    return Loop(str(row['id']), period, linear, tuple(points), _at(points, still_at))


def _oscillating(row: dict, kind: str, period: float, where: str) -> List[Tuple[float, Pose]]:
    """Whole turns at quarter stops, or rest -> strokes -> rest starting at `at`."""
    if kind == 'sweep':
        dx, dy = poses.number(row, 'dx', 0, where), poses.number(row, 'dy', 0, where)
        if dx == dy == 0:
            raise Refused('{}: sweep needs dx or dy in px'.format(where))
        rest, side = Pose(), (lambda s: Pose(dx=s * dx, dy=s * dy))
        swings = poses.count(row, where)
    else:
        ox, oy = poses.origin(row, kind, where)
        angle = poses.number(row, 'angle', 360 if kind == 'turn' else 0, where)
        if angle == 0 or abs(angle) > (360 if kind == 'turn' else 180):
            raise Refused('{}: {} needs an angle in degrees, not 0, at most {} either way'.format(
                where, kind, 360 if kind == 'turn' else 180))
        rest, side = Pose(ox=ox, oy=oy), (lambda s: Pose(rotate=s * angle, ox=ox, oy=oy))
        if kind == 'turn' and abs(angle) == 360:
            return [(period * quarter / 4, side(quarter / 4)) for quarter in range(5)]
        swings = poses.count(row, where) if kind == 'swing' else 1
    strokes = swings + 1
    move = poses.number(row, 'move', period / strokes, where)
    at = poses.number(row, 'at', 0, where)
    if at < 0 or at + move * strokes > period + 1e-9:
        raise Refused('{}: the motion from at {:g} s ({} strokes of {:g} s) ends after its period {:g} s'.format(
            where, at, strokes, move, period))
    points = [(0.0, rest), (at, rest)]
    for n in range(swings):
        points.append((at + move * (n + 1), side(1.0 if n % 2 == 0 or kind == 'turn' else -1.0)))
    return points + [(at + move * strokes, rest), (period, rest)]


def _sequence(row: dict, period: float, where: str) -> List[Tuple[float, Pose]]:
    rows = row.get('poses')
    if not isinstance(rows, list) or not 2 <= len(rows) <= config.MAX_STOPS:
        raise Refused('{}: poses lists 2 to {} poses, each with t (seconds) and what changes'.format(
            where, config.MAX_STOPS))
    base = poses.origin(row, 'sequence', where) if 'origin' in row else (0.0, 0.0)
    opacity = any(isinstance(item, dict) and 'opacity' in item for item in rows)
    points = [_pose(item, base, opacity, where) for item in rows]
    times = [at for at, _ in points]
    if times[0] != 0 or abs(times[-1] - period) > 1e-9 or any(b <= a for a, b in zip(times, times[1:])):
        raise Refused('{}: pose times t rise from 0 to the period {:g} s'.format(where, period))
    first, last = points[0][1], points[-1][1]
    if replace(first, rotate=0) != replace(last, rotate=0) or (last.rotate - first.rotate) % 360:
        raise Refused('{}: the last pose must match the first (turned by whole turns at most), so the loop has no '
                      'seam'.format(where))
    return points


def _pose(item, base: Tuple[float, float], opacity: bool, where: str) -> Tuple[float, Pose]:
    if not isinstance(item, dict) or set(item) - POSE_KEYS:
        raise Refused('{}: a pose is an object of {}; not {}'.format(
            where, ', '.join(sorted(POSE_KEYS)), ', '.join(sorted(set(item) - POSE_KEYS)) if isinstance(item, dict)
            else repr(item)))
    scale = item.get('scale', 1)
    pair = scale if isinstance(scale, list) and len(scale) == 2 else [scale, scale]
    if not all(poses.finite(value) for value in pair):
        raise Refused('{}: scale is a number or [x, y]'.format(where))
    ox, oy = poses.origin(item, 'pose', where) if 'origin' in item else base
    seen = poses.number(item, 'opacity', 1, where)
    if opacity and not 0 <= seen <= 1:
        raise Refused('{}: opacity is 0 to 1'.format(where))
    return poses.number(item, 't', -1, where), Pose(
        poses.number(item, 'dx', 0, where), poses.number(item, 'dy', 0, where), poses.number(item, 'rotate', 0, where),
        float(pair[0]), float(pair[1]), ox, oy, seen if opacity else None)


def _check_rate(points: Sequence[Tuple[float, Pose]], where: str) -> None:
    for (a, before), (b, after) in zip(points, points[1:]):
        if before != after and b - a < config.MIN_STROKE - 1e-9:
            raise Refused('{}: a stroke of {:.2f} s at {:g} s is faster than 3 Hz; at least {:.2f} s each'.format(
                where, b - a, a, config.MIN_STROKE))


def _at(points: Sequence[Tuple[float, Pose]], at: float) -> Pose:
    """The pose at `at` seconds, each number interpolated linearly between the stops around it."""
    for (a, before), (b, after) in zip(points, points[1:]):
        if a <= at <= b:
            ratio = (at - a) / (b - a) if b > a else 0.0
            dx, dy, rotate, sx, sy, ox, oy = [round(x + (y - x) * ratio, 4)
                                              for x, y in zip(_numbers(before), _numbers(after))]
            opacity = (None if before.opacity is None or after.opacity is None
                       else round(before.opacity + (after.opacity - before.opacity) * ratio, 4))
            return Pose(dx, dy, rotate, sx, sy, ox, oy, opacity)
    return points[-1][1]


def _numbers(pose: Pose) -> Tuple[float, ...]:
    return pose.dx, pose.dy, pose.rotate, pose.sx, pose.sy, pose.ox, pose.oy


def declarations(loop: Loop, pose: Pose) -> str:
    """The CSS of one pose, in one shape for the whole loop so the browser interpolates each function."""
    shown = loop.points + ((0.0, loop.still),)
    turns = any(p.rotate for _, p in shown)
    scales = any(p.sx != 1 or p.sy != 1 for _, p in shown)
    moves = turns or scales or any(p.dx or p.dy for _, p in shown)
    found = []
    if turns or scales:
        body = ' '.join(([('rotate({:g}deg)'.format(pose.rotate + 0.0))] if turns else []) +
                        (['scale({:g}, {:g})'.format(pose.sx + 0.0, pose.sy + 0.0)] if scales else []))
        found.append('transform: translate({:g}px, {:g}px) {} translate({:g}px, {:g}px)'.format(
            pose.ox + pose.dx + 0.0, pose.oy + pose.dy + 0.0, body, -pose.ox + 0.0, -pose.oy + 0.0))
    elif moves:
        found.append('transform: ' + poses.shifted(pose.dx, pose.dy))
    if pose.opacity is not None:
        found.append('opacity: {:g}'.format(pose.opacity))
    return '; '.join(found)


def stops(loop: Loop) -> List[Tuple[float, str]]:
    """(seconds into the period, declarations) of the loop's keyframes."""
    return [(at, declarations(loop, pose)) for at, pose in loop.points]


def rule(selector: str, name: str, loop: Loop) -> str:
    """The rule that starts the loop on its own period and sets its still pose."""
    return '{} {{ transform-box: view-box; transform-origin: 0 0; {}; animation: {} {:g}s {} infinite }}'.format(
        selector, declarations(loop, loop.still), name, loop.period, 'linear' if loop.linear else 'ease-in-out')
