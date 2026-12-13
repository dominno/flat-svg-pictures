"""The motion rules: reduced motion, eased timing (never steps()), at most 3 Hz, the keyframe budget, defined
keyframes, and no CSS transform on an element whose transform attribute places it. Pure."""
from __future__ import annotations

import re
from typing import Dict, List

from . import css, svg
from .findings import WARNING, Finding
from .stylepack import FLAT, StylePack

TURN = re.compile(r'rotate\(\s*(-?[\d.]+)(deg|turn)\s*\)')


def check(path: str, root: svg.Element, pack: StylePack = FLAT) -> List[Finding]:
    style = svg.text_of(root, 'style')
    started = css.animations(style)
    frames = css.keyframes(style)
    line = next((element.line for element in svg.walk(root) if element.tag == 'style'), root.line)
    found: List[Finding] = []
    if 'steps(' in style or 'step-start' in style or 'step-end' in style:
        found.append(Finding(path, line, 'steps', 'steps() jumps; ease every stroke (ease-in-out)'))
    if started and not css.has_reduced_motion(style):
        found.append(Finding(path, line, 'reduced-motion', 'add @media (prefers-reduced-motion: reduce) '
                                                           '{ * { animation: none !important } }'))
    if len(frames) > pack.limits.max_keyframes:
        found.append(Finding(path, line, 'budget', '{} @keyframes; at most {} per file'.format(
            len(frames), pack.limits.max_keyframes)))
    for name, stops in sorted(frames.items()):
        if len(stops) > pack.limits.max_stops:
            found.append(Finding(path, line, 'budget', '@keyframes {} has {} stops; at most {}'.format(
                name, len(stops), pack.limits.max_stops)))
    for animation in started:
        found += _animation(path, line, animation, frames, pack)
    return found + _transform_clash(path, root, started, frames)


def _animation(path: str, line: int, animation: css.Animation, frames: Dict[str, List[css.Stop]],
               pack: StylePack) -> List[Finding]:
    stops = frames.get(animation.name)
    if stops is None:
        return [Finding(path, line, 'keyframes', '{} starts @keyframes {}, which is not defined'.format(
            animation.selector, animation.name))]
    found = []
    # A rule that declares no duration (it comes from another rule, or nowhere) is not checkable here: skip the rate.
    shortest = _shortest_stroke(stops, animation.duration) if animation.timed else float('inf')
    minimum = 1 / pack.limits.max_motion_hz
    if shortest < minimum - 1e-9:
        found.append(Finding(path, line, 'rate', '{} ({}): a stroke of {:.2f} s is faster than {:g} Hz; make each '
                                                 'stroke at least {:.2f} s'.format(animation.selector, animation.name,
                                                                                 shortest, pack.limits.max_motion_hz,
                                                                                 minimum)))
    if animation.timing == 'linear' and not _whole_turns(stops):
        found.append(Finding(path, line, 'linear', '{} ({}) is linear; only whole turns may be, ease the rest'.format(
            animation.selector, animation.name), WARNING))
    return found


def _shortest_stroke(stops: List[css.Stop], duration: float) -> float:
    """The shortest time between two stops whose values differ (a hold is not a stroke), or the duration."""
    shortest = duration
    for before, after in zip(stops, stops[1:]):
        if _motion_values(before.declarations) != _motion_values(after.declarations):
            shortest = min(shortest, (after.at - before.at) / 100 * duration)
    return shortest


def _motion_values(declarations: str) -> str:
    # A keyframe's outgoing timing function changes interpolation, not the pose at that stop.
    return ';'.join(part.strip() for part in declarations.split(';')
                    if not part.strip().startswith('animation-timing-function:'))


def _whole_turns(stops: List[css.Stop]) -> bool:
    angles = []
    for stop in stops:
        match = TURN.search(stop.declarations)
        if not match:
            return False
        angles.append(float(match.group(1)) * (360 if match.group(2) == 'turn' else 1))
    return len(angles) >= 2 and (angles[-1] - angles[0]) % 360 == 0 and angles[-1] != angles[0]


def _transform_clash(path: str, root: svg.Element, started: List[css.Animation],
                     frames: Dict[str, List[css.Stop]]) -> List[Finding]:
    moved = {cls for animation in started for cls in animation.classes
             if any('transform' in stop.declarations for stop in frames.get(animation.name, []))}
    return [Finding(path, element.line, 'transform', 'class {} is moved by CSS, which replaces this element\'s '
                                                     'transform attribute; wrap it in its own <g>'.format(
                                                         sorted(moved & svg.classes(element))[0]))
            for element in svg.walk(root) if 'transform' in element.attrs and moved & svg.classes(element)]
