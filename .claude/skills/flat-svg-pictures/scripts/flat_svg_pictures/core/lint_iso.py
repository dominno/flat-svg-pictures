"""Isometric family checks; isolated from every other family's findings."""
from __future__ import annotations

import math
import re
from typing import Dict, List, Mapping

from . import colors, iso_transform, svg
from .css_selectors import Styles, _declarations, own as _own, styles as _styles
from .findings import Finding
from .iso import SUFFIX
from .stylepack import StylePack

DRAWING = ('polygon', 'path', 'rect', 'circle', 'ellipse', 'line', 'polyline', 'use')


def check(path: str, root: svg.Element, tokens: Mapping[str, str], pack: StylePack) -> List[Finding]:
    if pack.family != 'iso':
        return []
    styles = _styles(svg.text_of(root, 'style'))
    found: List[Finding] = []
    previous = -math.inf
    for element in svg.walk(root):
        if element.tag not in DRAWING:
            continue
        properties = _inherited(element, styles)
        label = any(e.tag == 'g' and 'label' in svg.classes(e) for e in svg.ancestors(element))
        if not label and element.tag == 'polygon':
            found += _axes(path, element)
            found += _tones(path, element, properties, tokens)
            order = _depth(element)
            if not math.isfinite(order) or order < previous - 0.00001:
                found.append(Finding(path, element.line, 'iso-order',
                                     'faces need finite data-depth + data-bias in non-decreasing document order'))
            if math.isfinite(order):
                previous = order
        if not label and (element.tag == 'polygon' or not any(
                svg.inside_class(element, c) for c in ('shadow', 'veil', 'captions'))):
            found += _alpha(path, element, properties)
        found += _ink(path, element, properties, label, pack)
    # Also inspect animation declarations and selectors that cannot be resolved by this source checker.
    for selector, props in styles:
        if any(_translucent(name, value) for name, value in props.items()):
            found.append(Finding(path, root.line, 'iso-alpha', 'stylesheet declares translucent solid paint'))
        if 'transform' in props:
            found.append(Finding(path, root.line, 'iso-axes', 'use SVG transform attributes for checked iso geometry'))
        if 'stroke' in props and props['stroke'] != 'none' and not re.search(r'\.label(?:\s|$)', selector):
            found.append(Finding(path, root.line, 'stroke', 'iso stylesheet ink must target a .label group'))
        if any(k in props for k in ('fill', 'stroke')) and not re.fullmatch(r'[\w*.#\s-]+', selector):
            found.append(Finding(path, root.line, 'iso-tones', 'use simple selectors for checked iso paint'))
    return found


def _inherited(element: svg.Element, styles: Styles) -> Dict[str, str]:
    result: Dict[str, str] = {}
    opacity = 1.0
    for current in (*reversed(tuple(svg.ancestors(element))), element):
        own = _own(current, styles)
        # opacity compounds through groups; other paint properties inherit.
        opacity *= _numeric(own.get('opacity', '1')) if own.get('opacity') != 'inherit' else 1
        result.update((k, v) for k, v in own.items() if v != 'inherit')
    result['opacity'] = str(opacity)
    return result


def _numeric(value: str) -> float:
    try:
        return float(value[:-1]) / 100 if value.endswith('%') else float(value)
    except ValueError:
        return math.nan


def _axes(path: str, element: svg.Element) -> List[Finding]:
    points = iso_transform.points(element)
    curved = element.attrs.get('data-iso-curve') == 'cyl'
    bad = len(points) < 3
    vertical = 0
    for a, b in zip(points, points[1:] + points[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        if math.hypot(dx, dy) < 1e-7:
            bad = True
            continue
        angle = math.degrees(math.atan2(dy, dx)) % 180
        vertical += abs(angle - 90) <= 0.5
        if not curved and min(abs(angle - axis) for axis in (30, 90, 150)) > 0.5:
            bad = True
    if curved and element.attrs.get('data-face') in ('left', 'right'):
        bad |= len(points) != 4 or vertical != 2
    own = _declarations(element.attrs.get('style', ''))
    if 'transform' in own or any('transform' in _declarations(p.attrs.get('style', ''))
                                 for p in svg.ancestors(element)):
        bad = True
    return [Finding(path, element.line, 'iso-axes',
                    'polygon edges must follow 30/90/150 degree axes within 0.5 degrees')] if bad else []


def _tones(path: str, element: svg.Element, props: Mapping[str, str], tokens: Mapping[str, str]) -> List[Finding]:
    side = element.attrs.get('data-face', '')
    material = next((e.attrs['data-material'] for e in (element, *svg.ancestors(element))
                     if 'data-material' in e.attrs), '')
    hatch = element.attrs.get('data-hatch') == 'true' and element.attrs.get('data-cut') == 'true'
    suffix = ('' if side == 'right' else '-shade') if hatch else SUFFIX.get(side, '')
    expected = colors.normalize(tokens.get(material + suffix, ''))
    actual = colors.normalize(props.get('fill', 'black'))
    triple = all(material + s in tokens for s in SUFFIX.values())
    if side in SUFFIX and triple and expected is not None and actual == expected:
        return []
    return [Finding(path, element.line, 'iso-tones',
                    'tag every face with data-face and data-material; top uses -light, left base, right -shade')]


def _depth(element: svg.Element) -> float:
    try:
        bias = next((e.attrs['data-bias'] for e in (element, *svg.ancestors(element))
                     if 'data-bias' in e.attrs), '0')
        return float(element.attrs.get('data-depth', 'nan')) + float(bias)
    except ValueError:
        return math.nan


def _translucent(name: str, value: str) -> bool:
    if name in ('opacity', 'fill-opacity', 'stroke-opacity'):
        level = _numeric(value)
        return not math.isfinite(level) or level < 1
    if name in ('fill', 'stroke'):
        colour = colors.normalize(value)
        return value.lower() == 'transparent' or (colour is not None and colour.startswith('#') and len(colour) == 9)
    return False


def _alpha(path: str, element: svg.Element, props: Mapping[str, str]) -> List[Finding]:
    if any(_translucent(k, v) for k, v in props.items()):
        return [Finding(path, element.line, 'iso-alpha', 'isometric solids must be fully opaque')]
    return []


def _ink(path: str, element: svg.Element, props: Mapping[str, str], label: bool, pack: StylePack) -> List[Finding]:
    stroke = props.get('stroke', 'none')
    if stroke == 'none':
        return []
    width = props.get('stroke-width', '1')
    px = _numeric(width[:-2] if width.endswith('px') else width)
    if label and any(abs(px - w) < 1e-9 for w in pack.weights):
        return []
    return [Finding(path, element.line, 'stroke', 'iso ink belongs only in a .label group at the pack weights')]
