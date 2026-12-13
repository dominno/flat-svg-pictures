"""Measured look checks, independent of lint and browser availability. Pure SVG and timeline evidence."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Mapping, Optional, Tuple
from . import look_motion, svg
from .errors import Refused
from .look_geometry import bounds, numbers, touches
from .look_scene import scene
from .stylepack import FLAT, StylePack
from .timeline import TimelinePlan


@dataclass(frozen=True)
class Measure:
    name: str
    value: Optional[float]
    minimum: Optional[float]
    maximum: Optional[float]
    ok: bool
    level: str = 'error'
    detail: str = ''


@dataclass(frozen=True)
class LookResult:
    style: str
    measures: List[Measure]
    bbox: Optional[Tuple[float, float, float, float]]
    contacts: List[dict]
    motion: dict
    problems: List[str]

    @property
    def ok(self) -> bool:
        return all(measure.ok for measure in self.measures)


def measure(document: str, tokens: Mapping[str, str], pack: StylePack = FLAT,
            plan: Optional[TimelinePlan] = None) -> LookResult:
    root = svg.parse(document)
    canvas = _canvas(root)
    shapes, problems = scene(root, tokens)
    contacts: List[dict] = []
    for index, a in enumerate(shapes):
        for b in shapes[index+1:]:
            if a.opacity > 0 and b.opacity > 0 and touches(a.points, b.points):
                contacts.append({'lines': [a.element.line, b.element.line], 'fills': [a.colour, b.colour],
                                 'delta_e': delta_e(a.colour, b.colour)})
    points = [point for shape in shapes for point in shape.points if shape.opacity > 0]
    bbox = bounds(points) if points else None
    share, margin = _coverage(bbox, canvas)
    # Touching shapes of one colour read as one region of one material, not as two neighbours to tell apart.
    distinct = [pair for pair in contacts if pair['delta_e'] > 0]
    contrast = min((pair['delta_e'] for pair in distinct), default=None)
    motion = look_motion.inspect(root, shapes, plan, canvas, pack.limits.max_motion_hz)
    limits = pack.limits
    measures = [Measure('geometry', float(len(problems)), 0, 0, not problems, detail='; '.join(problems)),
                Measure('delta_e', contrast, limits.min_delta_e, None,
                        contrast is None or contrast >= limits.min_delta_e, 'warning',
                        '{} touching pair(s) of different fills ({} of one fill ignored); CIE76, opaque RGB '
                        'components'.format(len(distinct), len(contacts) - len(distinct))),
                _bounded('subject_share', share, limits.min_subject_share, limits.max_subject_share),
                _bounded('edge_margin', margin, limits.min_edge_margin, None),
                Measure('motion_evidence', float(motion['samples']), None, None, motion['ok'],
                        detail=motion['source']),
                Measure('loop_difference', motion['loop_difference'], 0, 0,
                        motion['loop_difference'] in (None, 0), detail='endpoint declaration differences'),
                Measure('blank_frames', float(len(motion['blank_times'])), 0, 0, not motion['blank_times'],
                        detail='sampled timeline stops and interval midpoints, or the static pose')]
    return LookResult(pack.slug, measures, bbox, contacts, motion, problems)


def _bounded(name: str, value: float, minimum: Optional[float], maximum: Optional[float]) -> Measure:
    ok = (minimum is None or value >= minimum) and (maximum is None or value <= maximum)
    return Measure(name, value, minimum, maximum, ok)


def _canvas(root: svg.Element) -> tuple:
    if root.tag != 'svg':
        raise Refused('look needs an SVG root')
    values = numbers(root.attrs['viewBox']) if 'viewBox' in root.attrs else [0, 0,
        svg.number(root.attrs.get('width')), svg.number(root.attrs.get('height'))]
    if len(values) != 4 or not all(math.isfinite(v) for v in values) or min(values[2:]) <= 0:
        raise Refused('look needs a finite positive canvas (viewBox or width and height)')
    return tuple(values)


def _coverage(bbox: Optional[tuple], canvas: tuple) -> Tuple[float, float]:
    if bbox is None:
        return 0.0, 0.0
    x,y,r,b = bbox
    cx,cy,w,h = canvas
    return (r-x)*(b-y)/(w*h), min((x-cx)/w, (y-cy)/h, (cx+w-r)/w, (cy+h-b)/h)


def lab(colour: str) -> Tuple[float, float, float]:
    """sRGB -> D65 CIELAB. Alpha is deliberately not treated as contrast."""
    rgb = [int(colour[index:index+2],16)/255 for index in (1,3,5)]
    r,g,b = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    xyz = ((.4124564*r+.3575761*g+.1804375*b)/.95047,
           .2126729*r+.7151522*g+.0721750*b,
           (.0193339*r+.1191920*g+.9503041*b)/1.08883)
    x,y,z = [v**(1/3) if v > (6/29)**3 else v/(3*(6/29)**2)+4/29 for v in xyz]
    return 116*y-16, 500*(x-y), 200*(y-z)


def delta_e(a: str, b: str) -> float:
    return math.sqrt(sum((x-y)**2 for x,y in zip(lab(a),lab(b))))
