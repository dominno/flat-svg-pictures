"""Motion evidence for loop closure and ground-only frames, using generated timeline plans, or an object state
file's own keyframes over their own durations, rather than pixels."""
from __future__ import annotations

import math
import re
from typing import Dict, List, Optional, Tuple
from . import css, svg
from .errors import Refused
from .lint_motion import shortest_stroke
from .look_geometry import IDENTITY, apply, bounds, multiply, outline, transform
from .look_scene import Shape, declarations, matches, styles
from .timeline import TimelinePlan


NUMBER = re.compile(r'(?<![A-Za-z])-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?')
Poses = List[Tuple[str, Dict[str, str]]]  # (selector, declarations) applied over the static styles at one moment


def inspect(root: svg.Element, shapes: List[Shape], plan: Optional[TimelinePlan], canvas: tuple,
            max_hz: float = 3.0) -> dict:
    animations = css.animations(svg.text_of(root, 'style'))
    inline_motion = any('animation' in element.attrs.get('style', '') for element in svg.walk(root))
    if inline_motion:
        return {'source': 'not run: inline animation is outside the timeline plan',
                'loop_difference': None, 'blank_times': [], 'samples': 0, 'ok': False}
    if plan is None and animations and 'data-object' in root.attrs:
        return _object_loops(root, shapes, canvas, max_hz)
    if plan is None:
        return {'source': 'static' if not animations else 'not run: supply --timeline for animated SVG',
                'loop_difference': None, 'blank_times': [] if _static_visible(shapes, canvas) else [0.0],
                'samples': 1, 'ok': not animations}
    installed = svg.text_of(root, 'style')
    if plan.css not in installed:
        return {'source': 'not run: SVG does not contain the supplied timeline plan',
                'loop_difference': None, 'blank_times': [], 'samples': 0, 'ok': False}
    frames = css.keyframes(plan.css)
    installed_frames = css.keyframes(installed)
    if any(installed_frames.get(name) != stops for name, stops in frames.items()):
        return {'source': 'not run: timeline keyframes are overridden outside the plan',
                'loop_difference': None, 'blank_times': [], 'samples': 0, 'ok': False}
    planned = css.animations(plan.css)
    loop_names = {a.name for a in planned if 'infinite' in _rule(plan.css, a.selector)}
    difference = sum(_endpoints(frames.get(name, [])) for name in sorted(loop_names))
    # A loop on its own period (an ambient part) runs on its own clock; the rest run on the plan's.
    clocks = {a.name: (a.duration, True) if a.name in loop_names and a.timed and a.duration > 0
              else (plan.duration, False) for a in planned}
    times = _sample_times([(clocks[a.name][0], frames.get(a.name, [])) for a in planned], plan.duration)
    blanks = [at for at in sorted(times)
              if not _visible(root, shapes, [(a.selector, _pose(frames.get(a.name, []),
                                                                 _percent_at(at, *clocks[a.name])))
                                             for a in planned], canvas)]
    extra = {a.name for a in animations} - {a.name for a in planned}
    source = 'timeline plan' + ('' if plan.loop else ' (one-shot)')
    return {'source': source if not extra else 'not run: animations outside the timeline plan',
            'loop_difference': difference if loop_names else None, 'blank_times': blanks,
            'samples': len(times), 'ok': not extra, 'end_time': plan.duration}


def _object_loops(root: svg.Element, shapes: List[Shape], canvas: tuple, max_hz: float) -> dict:
    """An object state file's own motion: each animation sampled over its own duration (looping ones wrap)."""
    text = svg.text_of(root, 'style')
    frames, started = css.keyframes(text), css.animations(text)
    missing = sorted({a.name for a in started if a.name not in frames or not a.timed or a.duration <= 0})
    if missing:
        return {'source': 'not run: no timed @keyframes for ' + ', '.join(missing), 'loop_difference': None,
                'blank_times': [], 'samples': 0, 'ok': False}
    looping = [a for a in started if 'infinite' in _rule(text, a.selector) or a.alternate]
    difference = sum(_endpoints(frames[a.name]) for a in looping if not a.alternate)
    fastest = max(1 / shortest_stroke(frames[a.name], a.duration) for a in started)
    horizon = max(a.duration for a in started)
    times = _sample_times([(a.duration, frames[a.name]) for a in started], horizon)
    try:
        blanks = [at for at in sorted(times) if not _visible(root, shapes, [
            (a.selector, _pose(frames[a.name], _percent_at(at, a.duration, a in looping))) for a in started], canvas)]
    except Refused as problem:
        return {'source': 'not run: ' + str(problem), 'loop_difference': None, 'blank_times': [], 'samples': 0,
                'ok': False}
    ok = fastest <= max_hz + 1e-9
    return {'source': 'object loop: {} animation(s) over their own durations; fastest stroke {:.2f} s ({:.2f} Hz, '
                      'max {:g} Hz)'.format(len(started), 1/fastest, fastest, max_hz),
            'loop_difference': difference if looping else None, 'blank_times': blanks, 'samples': len(times),
            'ok': ok, 'max_hz': fastest}


def _sample_times(clocks: List[Tuple[float, List[css.Stop]]], horizon: float) -> set:
    """Every keyframe stop of every lap of each (duration, stops) up to `horizon`, and each midpoint between."""
    times = {0.0, horizon}
    for duration, stops in clocks:
        for lap in range(min(math.ceil(horizon / duration - 1e-9), 64)):
            times.update(min(horizon, (lap + stop.at/100) * duration) for stop in stops)
    ordered = sorted(times)
    times.update((a+b)/2 for a, b in zip(ordered, ordered[1:]))
    return times


def _percent_at(at: float, duration: float, looping: bool) -> float:
    """Where an animation stands at `at` seconds: a loop wraps (a full lap ends at 100%), a single play holds."""
    if not looping:
        return min(at, duration) / duration * 100
    lap = at % duration
    return 100.0 if at and lap == 0 else lap / duration * 100


def _rule(text: str, selector: str) -> str:
    return ' '.join(body for prelude, body in css.blocks(css.strip_comments(text)) if prelude == selector)


def _endpoints(stops: List[css.Stop]) -> int:
    if not stops or stops[0].at != 0 or stops[-1].at != 100:
        return 1
    a, b = declarations(stops[0].declarations), declarations(stops[-1].declarations)
    return sum(not _same(key, a.get(key), b.get(key)) for key in a.keys() | b.keys())


def _same(key: str, a: Optional[str], b: Optional[str]) -> bool:
    """Equal endpoint values; transforms compare as matrices, so a whole turn ends where it started."""
    if a is None or b is None or a == b or key != 'transform':
        return a == b
    try:
        return all(abs(x - y) < 1e-6 for x, y in zip(transform(a), transform(b)))
    except Refused:
        return False


def _pose(stops: List[css.Stop], percent: float) -> Dict[str, str]:
    if not stops:
        return {}
    left, right = stops[0], stops[-1]
    for first,last in zip(stops, stops[1:]):
        if first.at <= percent <= last.at:
            left, right = first,last
            break
    # Midpoint interpolation suffices for visibility intervals of generated eased opacity/translation.
    ratio = max(0.0, min(1.0, (percent-left.at)/(right.at-left.at))) if left.at != right.at else 0
    a, b = declarations(left.declarations), declarations(right.declarations)
    result = dict(a if ratio < 1 else b)
    if 'opacity' in a and 'opacity' in b:
        result['opacity'] = str(float(a['opacity'])*(1-ratio)+float(b['opacity'])*ratio)
    if 'transform' in a and 'transform' in b:
        result['transform'] = _mix(a['transform'], b['transform'], ratio)
    return result


def _mix(a: str, b: str, ratio: float) -> str:
    """A transform between two stops as a browser draws it: two lists of the same functions interpolate each
    number (a rotation turns through its angles); other pairs fall back to the matrices."""
    first, second = NUMBER.findall(a), NUMBER.findall(b)
    if NUMBER.sub('#', a) == NUMBER.sub('#', b) and len(first) == len(second):
        values = iter('{:.6f}'.format(float(x)*(1-ratio)+float(y)*ratio) for x, y in zip(first, second))
        return NUMBER.sub(lambda _: next(values), a)
    ma, mb = transform(a), transform(b)
    return 'matrix({})'.format(' '.join(str(x*(1-ratio)+y*ratio) for x, y in zip(ma, mb)))


def _visible(root: svg.Element, shapes: List[Shape], poses: Poses, canvas: tuple) -> bool:
    resolved = styles(root)
    for selector, pose in poses:
        for element in resolved:
            if matches(element, selector):
                resolved[element].update(pose)
    for shape in shapes:
        chain = list(reversed([shape.element]+list(svg.ancestors(shape.element))))
        matrix, opacity = IDENTITY, 1.0
        for element in chain:
            own = resolved[element]
            matrix = multiply(matrix, transform(own.get('transform', '')))
            opacity *= float(own.get('opacity', '1'))
        alpha = float(resolved[shape.element].get('fill-opacity', '1'))
        alpha *= int(shape.colour[7:], 16)/255 if len(shape.colour) == 9 else 1
        if opacity*alpha <= 1e-9:
            continue
        # Rebuild the world outline with each animated wrapper replacing its static transform.
        points = [apply(matrix, point) for point in outline(shape.element)]
        x,y,r,b = bounds(points)
        cx,cy,w,h = canvas
        if x < cx+w and r > cx and y < cy+h and b > cy:
            return True
    return False


def _static_visible(shapes: List[Shape], canvas: tuple) -> bool:
    cx,cy,w,h = canvas
    for shape in shapes:
        x,y,r,b = bounds(shape.points)
        if shape.opacity > 0 and x < cx+w and r > cx and y < cy+h and b > cy:
            return True
    return False
