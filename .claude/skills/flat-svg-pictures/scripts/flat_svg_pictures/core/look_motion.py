"""Timeline evidence for loop closure and ground-only frames, using generated plans rather than pixels."""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple
from . import css, svg
from .look_geometry import IDENTITY, apply, bounds, multiply, outline, transform
from .look_scene import Shape, declarations, matches, styles
from .timeline import TimelinePlan


def inspect(root: svg.Element, shapes: List[Shape], plan: Optional[TimelinePlan], canvas: tuple) -> dict:
    animations = css.animations(svg.text_of(root, 'style'))
    inline_motion = any('animation' in element.attrs.get('style', '') for element in svg.walk(root))
    if inline_motion:
        return {'source': 'not run: inline animation is outside the timeline plan',
                'loop_difference': None, 'blank_times': [], 'samples': 0, 'ok': False}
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
    loop_names = {a.name for a in css.animations(plan.css) if 'infinite' in _rule(plan.css, a.selector)}
    difference = sum(_endpoints(frames.get(name, [])) for name in sorted(loop_names))
    times = {0.0, plan.duration}
    for stops in frames.values():
        times.update(stop.at*plan.duration/100 for stop in stops)
    ordered = sorted(times)
    times.update((a+b)/2 for a,b in zip(ordered, ordered[1:]))
    blanks = [at for at in sorted(times) if not _visible(root, shapes, plan, at, canvas)]
    known = {a.name for a in css.animations(plan.css)}
    extra = {a.name for a in animations} - known
    return {'source': 'timeline plan' if not extra else 'not run: animations outside the timeline plan',
            'loop_difference': difference if loop_names else None, 'blank_times': blanks,
            'samples': len(times), 'ok': not extra}


def _rule(text: str, selector: str) -> str:
    return ' '.join(body for prelude, body in css.blocks(css.strip_comments(text)) if prelude == selector)


def _endpoints(stops: List[css.Stop]) -> int:
    if not stops or stops[0].at != 0 or stops[-1].at != 100:
        return 1
    a, b = declarations(stops[0].declarations), declarations(stops[-1].declarations)
    return sum(a.get(key) != b.get(key) for key in a.keys() | b.keys())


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
        ma, mb = transform(a['transform']), transform(b['transform'])
        result['transform'] = 'matrix({})'.format(' '.join(str(x*(1-ratio)+y*ratio) for x,y in zip(ma,mb)))
    return result


def _visible(root: svg.Element, shapes: List[Shape], plan: TimelinePlan, at: float, canvas: tuple) -> bool:
    resolved = styles(root)
    frames = css.keyframes(plan.css)
    for animation in css.animations(plan.css):
        stops = frames.get(animation.name, [])
        pose = _pose(stops, at/plan.duration*100)
        for element in resolved:
            if matches(element, animation.selector):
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
