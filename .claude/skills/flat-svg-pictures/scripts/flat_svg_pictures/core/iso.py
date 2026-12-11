"""Deterministic JSON scenes to isometric polygon fragments. Pure, Python 3.9+."""
from __future__ import annotations

import json
import math
import re
from typing import List, Mapping, Tuple

from . import colors
from .errors import Refused
from .iso_geometry import Face, Point, extrude, project
from .json_data import unique_object
from .markup import escape

SUFFIX = {'top': '-light', 'left': '', 'right': '-shade'}
NAME = re.compile(r'^[A-Za-z_][\w-]*$')


def number(value, name: str, positive: bool = False) -> float:
    if type(value) not in (int, float):
        raise Refused('{}: expected a finite number'.format(name))
    try:
        result = float(value)
    except OverflowError:
        raise Refused('{}: expected a finite number'.format(name))
    if not math.isfinite(result) or abs(result) > 1e6 or (positive and result <= 0):
        raise Refused('{}: expected {}number within +/-1000000'.format(name, 'a positive ' if positive else 'a '))
    return result


def record(value, name: str, keys: Tuple[str, ...]) -> dict:
    if not isinstance(value, dict) or set(value) - set(keys):
        raise Refused('{}: expected an object with keys {}'.format(name, ', '.join(keys)))
    return value


def vector(value, name: str, length: int, positive: bool = False) -> List[float]:
    if not isinstance(value, list) or len(value) != length:
        raise Refused('{}: expected {} numbers'.format(name, length))
    return [number(item, name, positive) for item in value]


def parse(text: str) -> dict:
    try:
        return record(json.loads(text, object_pairs_hook=unique_object), 'scene', ('objects', 'seed'))
    except ValueError as problem:
        raise Refused('scene: invalid JSON: {}'.format(problem))


def render(scene: dict, tokens: Mapping[str, str]) -> str:
    """Return a <g> fragment; the caller supplies the SVG canvas and placement."""
    record(scene, 'scene', ('objects', 'seed'))
    if type(scene.get('seed', 0)) is not int:
        raise Refused('seed: expected an integer')
    objects = scene.get('objects')
    if not isinstance(objects, list) or not 1 <= len(objects) <= 1000:
        raise Refused('objects: expected 1 to 1000 primitives')
    faces = [face for item in objects for face in _primitive(item, tokens)]
    # Stable ties preserve input order; hatch strips share the support face's sort key.
    ordered = sorted(enumerate(faces), key=lambda pair: (pair[1].depth + pair[1].bias, pair[0]))
    body = '\n'.join(_polygon(face, tokens) for _, face in ordered)
    return '<g data-iso="scene">\n' + body + '\n</g>\n'


def _material(value, tokens: Mapping[str, str]) -> str:
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise Refused('material: expected a token name')
    for suffix in SUFFIX.values():
        colour = colors.normalize(tokens.get(value + suffix, ''))
        if colour is None or not colour.startswith('#') or len(colour) != 7:
            raise Refused('material {} needs three opaque token colours'.format(value))
    return value


def _primitive(value, tokens: Mapping[str, str]) -> List[Face]:
    obj = record(value, 'primitive', ('type', 'at', 'size', 'material', 'bias', 'footprint', 'height',
                                     'radius', 'facets', 'layers', 'cut'))
    kind = obj.get('type')
    if kind not in ('box', 'prism', 'cyl', 'stack'):
        raise Refused('type: expected box, prism, cyl or stack')
    extras = {'box': ('size',), 'stack': ('size', 'layers'), 'prism': ('footprint', 'height'),
              'cyl': ('radius', 'height', 'facets')}
    if set(obj) - {'type', 'at', 'material', 'bias', 'cut'} - set(extras[kind]):
        raise Refused('primitive: fields do not match type {}'.format(kind))
    at = vector(obj.get('at', [0, 0, 0]), 'at', 3)
    bias = number(obj.get('bias', 0), 'bias')
    material = _material(obj.get('material'), tokens)
    points, height = _footprint(obj, kind)
    cut = _cut(obj.get('cut'), points)
    layers = obj.get('layers') if kind == 'stack' else [{'height': height, 'material': material}]
    if not isinstance(layers, list) or not 1 <= len(layers) <= 64:
        raise Refused('layers: expected 1 to 64 strata')
    result: List[Face] = []
    z = at[2]
    translated = [(x + at[0], y + at[1]) for x, y in points]
    for layer in layers:
        row = record(layer, 'layer', ('height', 'material'))
        rise = number(row.get('height'), 'layer.height', True)
        tone = _material(row.get('material', material), tokens)
        result += extrude(translated, z, rise, tone, bias, kind == 'cyl', cut)
        z += rise
    return result


def _footprint(obj: dict, kind: str) -> Tuple[List[Point], float]:
    if kind == 'stack':
        width, depth = vector(obj.get('size'), 'size', 2, True)
        return [(0, 0), (width, 0), (width, depth), (0, depth)], 0
    if kind == 'box':
        width, depth, height = vector(obj.get('size'), 'size', 3, True)
        return [(0, 0), (width, 0), (width, depth), (0, depth)], height
    height = number(obj.get('height'), 'height', True)
    if kind == 'cyl':
        radius = number(obj.get('radius'), 'radius', True)
        facets = obj.get('facets', 24)
        if type(facets) is not int or not 8 <= facets <= 96 or facets % 4:
            raise Refused('facets: expected a multiple of 4 from 8 to 96')
        return [(radius * math.cos(2 * math.pi * i / facets),
                 radius * math.sin(2 * math.pi * i / facets)) for i in range(facets)], height
    return _prism(obj.get('footprint')), height


def _prism(value) -> List[Point]:
    if not isinstance(value, list) or not 4 <= len(value) <= 64:
        raise Refused('footprint: expected 4 to 64 orthogonal, simple perimeter points')
    pairs = [vector(item, 'footprint point', 2) for item in value]
    points = [(x, y) for x, y in pairs]
    edges = list(zip(points, points[1:] + points[:1]))
    for a, b in edges:
        if (a[0] == b[0]) == (a[1] == b[1]):
            raise Refused('footprint: every edge must follow x or y and have positive length')
    for i, (a, b) in enumerate(edges):
        for j, (c, d) in enumerate(edges[:i]):
            if i - j == 1 or (j == 0 and i == len(edges) - 1):
                continue
            if _intersects(a, b, c, d):
                raise Refused('footprint: perimeter must not cross or touch itself')
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in edges)
    if area == 0:
        raise Refused('footprint: needs a nonzero area')
    return points if area > 0 else list(reversed(points))


def _intersects(a, b, c, d) -> bool:
    return (max(min(a[0], b[0]), min(c[0], d[0])) <= min(max(a[0], b[0]), max(c[0], d[0]))
            and max(min(a[1], b[1]), min(c[1], d[1])) <= min(max(a[1], b[1]), max(c[1], d[1])))


def _cut(value, points: List[Point]) -> Tuple[int, float, int]:
    if value is None:
        return -1, 0, 1
    data = record(value, 'cut', ('face', 'depth', 'steps'))
    face = data.get('face', 'top')
    if not isinstance(face, str) or face not in SUFFIX:
        raise Refused('cut.face: expected top, left or right')
    axis = 0 if face == 'right' else 1
    span = max(p[axis] for p in points) - min(p[axis] for p in points)
    depth = number(data.get('depth', span / 2), 'cut.depth', True)
    steps = data.get('steps', 3)
    if depth >= span or type(steps) is not int or not 2 <= steps <= 16:
        raise Refused('cut: depth must be smaller than the footprint span; steps must be 2 to 16')
    return axis, depth, steps


def _fmt(value: float) -> str:
    return '{:.6f}'.format(0 if abs(value) < 0.0000005 else value).rstrip('0').rstrip('.')


def _polygon(face: Face, tokens: Mapping[str, str]) -> str:
    points = ' '.join('{},{}'.format(_fmt(x), _fmt(y)) for x, y in map(project, face.vertices))
    suffix = SUFFIX[face.side]
    # Cut hatching reuses the shade token; data-hatch describes this intentional overlay.
    fill = tokens[face.material + (('' if face.side == 'right' else '-shade') if face.hatch else suffix)]
    attrs = [('points', points), ('data-face', face.side), ('data-material', face.material),
             ('data-depth', _fmt(face.depth)), ('fill', fill)]
    if face.bias:
        attrs.append(('data-bias', _fmt(face.bias)))
    if face.curved:
        attrs.append(('data-iso-curve', 'cyl'))
    if face.cut:
        attrs.append(('data-cut', 'true'))
    if face.hatch:
        attrs.append(('data-hatch', 'true'))
    return '  <polygon ' + ' '.join('{}="{}"'.format(k, escape(v)) for k, v in attrs) + '/>'
