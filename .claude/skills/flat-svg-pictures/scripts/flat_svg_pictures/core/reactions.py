"""Part reactions of a timeline: turn (through one angle or several), lift, press, swing, sweep or flip one part of
a station (class <name>-at-<id>-part), with an optional mark (<name>-at-<id>-mark) that appears when the first stroke
lands. Each stroke is eased and at least 1/3 s; the rule's own transform is the still pose. Looping parts return to
rest before the loop closes; one-shot parts play once and hold their end pose. Pure."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

from . import config, poses, svg
from .errors import Refused

KINDS = ('turn', 'lift', 'press', 'swing', 'sweep', 'flip')
COMMON = {'delay', 'move', 'back', 'hold', 'mark'}
OWN = {'turn': {'angle', 'angles', 'origin'}, 'lift': {'dx', 'dy'}, 'press': {'depth'},
       'swing': {'angle', 'origin', 'count'}, 'sweep': {'dx', 'dy', 'count'}, 'flip': {'origin'}}
PARAMETERS = COMMON | {key for keys in OWN.values() for key in keys}
ROW = {'id', 'x', 'y', 'dwell', 'react', 'at'}
Strokes = Tuple[Tuple[float, str], ...]


@dataclass(frozen=True)
class Part:
    kind: str
    strokes: Strokes  # (seconds, pose reached) of each stroke after the start, in order
    rest: str
    delay: float
    back: float  # seconds of the return stroke (up, for a press)
    hold: Optional[float]  # None: hold until the move back lands at the loop's end (turn, lift, flip)
    mark: bool
    timed_return: bool = False  # hold or back was given

    @property
    def move(self) -> float:
        """Seconds of the first stroke: the mark appears when it lands."""
        return self.strokes[0][0]

    @property
    def pose(self) -> str:
        """The reacted pose: where the last stroke lands."""
        return self.strokes[-1][1]

    @property
    def settles(self) -> bool:
        """The last stroke lands at rest (swing, sweep, a turn whose angles end at 0): no hold, no way back."""
        return self.pose == self.rest


@dataclass(frozen=True)
class Clock:
    """What a part reaction needs from its timeline: loop length, the token's end, the fade, looping or once."""
    duration: float
    end: float
    fade: float
    loop: bool


def parse(row: dict, kind: str, fade: float, where: str) -> Part:
    """The part reaction of a station or parts row; refuses unknown or unsafe parameters."""
    unknown = sorted(set(row) - COMMON - OWN[kind] - ROW)
    if unknown:
        raise Refused('{}: unknown parameter {} for react {}'.format(where, ', '.join(unknown), kind))
    mark = row.get('mark', False)
    if not isinstance(mark, bool):
        raise Refused('{}: mark is true or false'.format(where))
    rest, targets = _poses(row, kind, where)
    moves = _moves(row, len(targets), fade, where)
    back = poses.number(row, 'back', moves[-1], where)
    if min(moves + [back]) < config.MIN_STROKE - 1e-9:
        raise Refused('{}: move {} s and back {:g} s: faster than 3 Hz; at least {:.2f} s each'.format(
            where, ', '.join('{:g}'.format(move) for move in moves), back, config.MIN_STROKE))
    hold = poses.number(row, 'hold', math.nan, where) if 'hold' in row else (0.0 if kind == 'press' else None)
    delay = poses.number(row, 'delay', 0, where)
    if delay < 0 or (hold is not None and hold < 0):
        raise Refused('{}: delay and hold are seconds >= 0'.format(where))
    part = Part(kind, tuple(zip(moves, targets)), rest, delay, back, hold, mark, 'hold' in row or 'back' in row)
    if part.settles and part.timed_return:
        raise Refused('{}: this {} ends at rest by itself; leave out hold and back'.format(where, kind))
    return part


def _moves(row: dict, strokes: int, fade: float, where: str) -> List[float]:
    """Seconds of each stroke: one shared `move` (default the fade), or with `angles` one per angle."""
    value = row.get('move', fade)
    if not isinstance(value, list):
        return [poses.number(row, 'move', fade, where)] * strokes
    if 'angles' not in row or len(value) != strokes:
        raise Refused('{}: move is one number of seconds, or with angles a list of one per angle'.format(where))
    return [poses.number({'move': item}, 'move', 0, where) for item in value]


def refuse_parameters(row: dict, where: str) -> None:
    """Part parameters on a whole-station reaction are a mistake, never silently ignored."""
    given = sorted(set(row) & PARAMETERS)
    if given:
        raise Refused('{}: {} belong(s) to a part reaction ({}), not react {}'.format(
            where, ', '.join(given), ', '.join(KINDS), row.get('react', 'pulse')))


def _poses(row: dict, kind: str, where: str) -> Tuple[str, List[str]]:
    """The rest pose and the pose each stroke reaches, in the part's own px."""
    if kind in ('turn', 'swing', 'flip'):
        pivot = poses.origin(row, kind, where)
        if kind == 'flip':
            return poses.mirrored(pivot, False), [poses.mirrored(pivot, True)]
        if kind == 'turn':
            return poses.turned(pivot, 0), [poses.turned(pivot, angle) for angle in _angles(row, where)]
        angle = poses.number(row, 'angle', 0, where)
        if angle == 0 or abs(angle) > 180:
            raise Refused('{}: swing needs an angle in degrees, not 0, at most 180 either way'.format(where))
        return poses.turned(pivot, 0), _rocking(lambda side: poses.turned(pivot, side * angle), row, where)
    if kind in ('lift', 'sweep'):
        dx, dy = poses.number(row, 'dx', 0, where), poses.number(row, 'dy', 0, where)
        if dx == dy == 0:
            raise Refused('{}: {} needs dx or dy in px'.format(where, kind))
        if kind == 'lift':
            return poses.shifted(0, 0), [poses.shifted(dx, dy)]
        return poses.shifted(0, 0), _rocking(lambda side: poses.shifted(side * dx, side * dy), row, where)
    depth = poses.number(row, 'depth', 4, where)
    if depth <= 0:
        raise Refused('{}: press needs a depth > 0 px (down)'.format(where))
    return 'translateY(0px)', ['translateY({:g}px)'.format(depth)]


def _rocking(side, row: dict, where: str) -> List[str]:
    return [pose for _, pose in poses.oscillation(side, poses.count(row, where), 0)]


def _angles(row: dict, where: str) -> List[float]:
    """One `angle`, or the `angles` a turn passes through in order (the first not 0, no angle twice in a row)."""
    if 'angles' not in row:
        angle = poses.number(row, 'angle', 0, where)
        if angle == 0 or abs(angle) > 360:
            raise Refused('{}: turn needs an angle in degrees, not 0, at most 360 either way'.format(where))
        return [angle]
    if 'angle' in row:
        raise Refused('{}: give angle or angles, not both'.format(where))
    angles = row['angles']
    if (not isinstance(angles, list) or not 1 <= len(angles) <= 8 or not all(poses.finite(a) for a in angles)
            or angles[0] == 0 or any(abs(a) > 360 for a in angles) or any(a == b for a, b in zip(angles, angles[1:]))):
        raise Refused('{}: angles lists 1 to 8 degrees in order, the first not 0, each at most 360 either way, '
                      'none the same as the one before'.format(where))
    return [float(angle) for angle in angles]


def part_points(part: Part, start: float, clock: Clock, where: str) -> List[Tuple[float, str]]:
    """(seconds, transform) stops of the part, starting its move at `start` (arrival or `at`)."""
    t = start + part.delay
    points = [(0.0, part.rest), (t, part.rest)]
    for move, pose in part.strokes:
        t += move
        points.append((t, pose))
    landed = t
    if part.settles:
        done = landed
    elif part.kind != 'press' and not clock.loop:
        if part.timed_return:
            raise Refused('{}: a one-shot {} holds its pose to the end; leave out hold and back'.format(
                where, part.kind))
        done = landed
    else:
        hold = part.hold if part.hold is not None else clock.duration - landed - part.back
        done = landed + hold + part.back if hold >= 0 else math.inf
        points += [(landed + hold, part.pose), (done, part.rest)]
    if done > clock.duration + 1e-9:
        raise Refused('{}: the {} ends after the {} ({:g} s); shorten delay, move or hold'.format(
            where, part.kind, 'loop' if clock.loop else 'timeline duration', clock.duration))
    return points + [(clock.duration, points[-1][1])]


def mark_points(part: Part, start: float, clock: Clock, where: str) -> List[Tuple[float, str]]:
    """(seconds, opacity) stops of the mark: it fades in when the move lands and stays (until `end` in a loop)."""
    landed = start + part.delay + part.move
    points = [(0.0, '0'), (landed, '0'), (landed + clock.fade, '1')]
    if clock.loop:
        if landed + clock.fade > clock.end + 1e-9:
            raise Refused('{}: the mark lands at {:.2f} s, after the timeline ends at {:g} s'.format(
                where, landed + clock.fade, clock.end))
        points += [(clock.end, '1'), (clock.end + clock.fade, '0')]
    elif landed + clock.fade > clock.duration + 1e-9:
        raise Refused('{}: the mark lands after the timeline duration {:g} s'.format(where, clock.duration))
    return points + [(clock.duration, points[-1][1])]


def still(part: Part, loop: bool) -> str:
    """The pose with animations off: the reacted pose (the last angle of a turn); a swing or sweep, and a one-shot
    press, show the rest pose they end in."""
    return part.rest if part.kind == 'press' and not loop else part.pose


def rule(selector: str, name: str, clock: Clock, transform: Optional[str] = None) -> str:
    """The rule that starts one reaction: looping or once with forwards fill; a part also sets its still pose."""
    repeat = 'infinite' if clock.loop else '1 both'
    pose = ('transform-box: view-box; transform-origin: 0 0; transform: {}; '.format(transform)
            if transform is not None else '')
    return '{} {{ {}animation: {} {:g}s ease-in-out {} }}'.format(selector, pose, name, clock.duration, repeat)


def classes(name: str, ids: Sequence[Tuple[str, Part]]) -> List[str]:
    """The selectors a list of part reactions animates, for the reduced-motion rule."""
    found = []
    for row_id, part in ids:
        found.append('.{}-at-{}-part'.format(name, row_id))
        if part.mark:
            found.append('.{}-at-{}-mark'.format(name, row_id))
    return found


def validate(document: str, targets: Sequence[str]) -> None:
    """Before splicing: every part and mark class names an element, none of which carries a transform attribute."""
    elements = list(svg.walk(svg.parse(document)))
    for name in targets:
        found = [element for element in elements if name in svg.classes(element)]
        if not found:
            raise Refused('the view has no element with class="{}"; put it on the part to move'.format(name))
        if any('transform' in element.attrs for element in found):
            raise Refused('class {} sits on an element with a transform attribute, which CSS would replace; '
                          'wrap the part in its own <g>'.format(name))
