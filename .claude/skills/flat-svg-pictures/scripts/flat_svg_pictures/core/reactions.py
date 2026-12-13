"""Part reactions of a timeline: turn, lift or press one part of a station (class <name>-at-<id>-part), with an
optional mark (<name>-at-<id>-mark) that appears when the move lands. Each move is eased and at least 1/3 s; the
rule's own transform is the still pose. Looping parts return to rest before the loop closes; one-shot parts play
once and hold their end pose. Pure."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple

from . import config, svg
from .errors import Refused

KINDS = ('turn', 'lift', 'press')
COMMON = {'delay', 'move', 'back', 'hold', 'mark'}
OWN = {'turn': {'angle', 'origin'}, 'lift': {'dx', 'dy'}, 'press': {'depth'}}
PARAMETERS = COMMON | {key for keys in OWN.values() for key in keys}


@dataclass(frozen=True)
class Part:
    kind: str
    pose: str  # the reacted transform
    rest: str
    delay: float
    move: float
    back: float  # seconds of the return stroke (up, for a press)
    hold: Optional[float]  # None: hold until the move back lands at the loop's end (turn, lift)
    mark: bool


@dataclass(frozen=True)
class Clock:
    """What a part reaction needs from its timeline: loop length, the token's end, the fade, looping or once."""
    duration: float
    end: float
    fade: float
    loop: bool


def parse(row: dict, kind: str, fade: float, where: str) -> Part:
    """The part reaction of a station or parts row; refuses unknown or unsafe parameters."""
    unknown = sorted(set(row) - PARAMETERS - {'id', 'x', 'y', 'dwell', 'react', 'at'})
    if unknown:
        raise Refused('{}: unknown parameter {} for react {}'.format(where, ', '.join(unknown), kind))
    mark = row.get('mark', False)
    if not isinstance(mark, bool):
        raise Refused('{}: mark is true or false'.format(where))
    move = _number(row, 'move', fade, where)
    back = _number(row, 'back', move, where)
    if min(move, back) < config.MIN_STROKE - 1e-9:
        raise Refused('{}: move {:g} s and back {:g} s: faster than 3 Hz; at least {:.2f} s each'.format(
            where, move, back, config.MIN_STROKE))
    hold = _number(row, 'hold', math.nan, where) if 'hold' in row else (0.0 if kind == 'press' else None)
    delay = _number(row, 'delay', 0, where)
    if delay < 0 or (hold is not None and hold < 0):
        raise Refused('{}: delay and hold are seconds >= 0'.format(where))
    pose, rest = _poses(row, kind, where)
    return Part(kind, pose, rest, delay, move, back, hold, mark)


def refuse_parameters(row: dict, where: str) -> None:
    """Part parameters on a whole-station reaction are a mistake, never silently ignored."""
    given = sorted(set(row) & PARAMETERS)
    if given:
        raise Refused('{}: {} belong(s) to turn, lift or press, not react {}'.format(
            where, ', '.join(given), row.get('react', 'pulse')))


def _poses(row: dict, kind: str, where: str) -> Tuple[str, str]:
    if kind == 'turn':
        angle = _number(row, 'angle', 0, where)
        origin = row.get('origin')
        if not isinstance(origin, list) or len(origin) != 2 or not all(_finite(value) for value in origin):
            raise Refused('{}: turn needs origin [x, y], the pivot in the part\'s own px'.format(where))
        if angle == 0 or abs(angle) > 360:
            raise Refused('{}: turn needs an angle in degrees, not 0, at most 360 either way'.format(where))
        x, y = origin

        def turned(degrees: float) -> str:
            return 'translate({:g}px, {:g}px) rotate({:g}deg) translate({:g}px, {:g}px)'.format(
                x, y, degrees, -x, -y)
        return turned(angle), turned(0)
    if kind == 'lift':
        dx, dy = _number(row, 'dx', 0, where), _number(row, 'dy', 0, where)
        if dx == dy == 0:
            raise Refused('{}: lift needs dx or dy in px'.format(where))
        return 'translate({:g}px, {:g}px)'.format(dx, dy), 'translate(0px, 0px)'
    depth = _number(row, 'depth', 4, where)
    if depth <= 0:
        raise Refused('{}: press needs a depth > 0 px (down)'.format(where))
    return 'translateY({:g}px)'.format(depth), 'translateY(0px)'


def _finite(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _number(row: dict, key: str, default: float, where: str) -> float:
    value = row.get(key, default)
    if not _finite(value):
        raise Refused('{}: {} must be a finite number'.format(where, key))
    return float(value)


def part_points(part: Part, start: float, clock: Clock, where: str) -> List[Tuple[float, str]]:
    """(seconds, transform) stops of the part, starting its move at `start` (arrival or `at`)."""
    t = start + part.delay
    landed = t + part.move
    points = [(0.0, part.rest), (t, part.rest), (landed, part.pose)]
    if part.kind != 'press' and not clock.loop:
        if part.hold is not None or part.back != part.move:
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
    """The pose with animations off: the reacted pose, except a one-shot press, which ends back up."""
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
