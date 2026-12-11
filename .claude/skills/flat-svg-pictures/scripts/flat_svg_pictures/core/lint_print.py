"""Print-family source contract: one translated multiply group per ink and bounded plate geometry."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Mapping, Tuple

from . import colors, plate_geometry as geometry, svg
from .errors import Refused
from .findings import Finding
from .lint_profile import _css_sources, _declarations, _inherited, _properties
from .stylepack import StylePack


@dataclass(frozen=True)
class Plate:
    element: svg.Element
    shapes: Tuple[geometry.Polygon, ...]


def check(path: str, root: svg.Element, tokens: Mapping[str, str], pack: StylePack) -> List[Finding]:
    groups = [e for e in svg.walk(root) if 'plate' in svg.classes(e)]
    found = _outside(path, root, groups)
    if len(groups) > 32 or sum(len(list(svg.walk(g))) for g in groups) > 1024:
        return found + [Finding(path, root.line, 'plates-per-area', 'at most 32 plates and 1024 plate elements can be inspected')]
    inks = [tokens.get(e.attrs.get('data-ink', '')) for e in groups]
    maximum = pack.limits.max_inks
    if maximum is None or len(set(inks) - {None}) > maximum:
        found.append(Finding(path, root.line, 'inks', 'print pack needs max_inks and at most that many ink colours'))
    seen = set()
    plates = []
    for element, ink in zip(groups, inks):
        if ink is None or ink in seen:
            found.append(Finding(path, element.line, 'inks', 'data-ink must name a token, with one group per ink colour'))
        seen.add(ink)
        found += _plate_contract(path, root, element, ink)
        try:
            offset = geometry.translation(element.attrs.get('transform', ''))
            distance = math.hypot(*offset)
            if not pack.limits.min_registration_px <= distance <= pack.limits.max_registration_px:
                raise Refused('offset magnitude {:g} px must be in {:g} to {:g} px'.format(
                    distance, pack.limits.min_registration_px, pack.limits.max_registration_px))
        except Refused as problem:
            found.append(Finding(path, element.line, 'registration', str(problem)))
            continue
        try:
            plates.append(Plate(element, _shapes(element, offset)))
        except Refused as problem:
            found.append(Finding(path, element.line, 'plates-per-area', str(problem)))
    return found + _overlaps(path, plates)


def _outside(path: str, root: svg.Element, groups: List[svg.Element]) -> List[Finding]:
    found = []
    for element in svg.walk(root):
        if element.tag == 'style':
            for properties in _css_sources(element.text):
                if set(properties) & {'fill', 'stroke', 'transform', 'd', 'x', 'y', 'r', 'rx', 'ry', 'cx', 'cy',
                                      'width', 'height', 'opacity', 'fill-opacity', 'display', 'visibility',
                                      'mix-blend-mode', 'animation', 'animation-name', 'all'}:
                    found.append(Finding(path, element.line, 'plates-per-area',
                                         'print geometry and paint must use attributes or inline style, not selectors'))
        if element is root:
            if 'transform' in _properties(element):
                found.append(Finding(path, element.line, 'registration', 'the print root must not transform the plates'))
            if set(_properties(element)) & {'clip-path', 'mask', 'filter', 'opacity', 'fill-opacity', 'display',
                                            'visibility'}:
                found.append(Finding(path, element.line, 'plates-per-area', 'the root must not hide or clip plates'))
        if element.tag in ('svg', 'g', 'title', 'desc', 'style', 'metadata'):
            continue
        in_plate = any(p in (element, *svg.ancestors(element)) for p in groups)
        if not in_plate and not any(svg.inside_class(element, c) for c in ('paper', 'captions')):
            found.append(Finding(path, element.line, 'inks', 'put drawn geometry inside an ink plate or paper group'))
    return found


def _plate_contract(path: str, root: svg.Element, element: svg.Element, ink) -> List[Finding]:
    found = []
    properties = _properties(element)
    if element.tag != 'g' or element.parent is not root:
        found.append(Finding(path, element.line, 'registration', 'each plate must be a direct child <g> of the SVG'))
    if _declarations(element.attrs.get('style', '')).get('mix-blend-mode') != 'multiply':
        found.append(Finding(path, element.line, 'inks', 'each plate needs inline mix-blend-mode:multiply'))
    if (colors.normalize(properties.get('fill', '')) != ink or ink is None
            or not ink.startswith('#') or len(ink) != 7):
        found.append(Finding(path, element.line, 'inks', 'give the plate an opaque RGB fill matching its data-ink token'))
    if element.attrs.get('data-knockout', 'false') not in ('true', 'false'):
        found.append(Finding(path, element.line, 'knockout', 'data-knockout must be true or false'))
    for child in svg.walk(element):
        own = _properties(child)
        paint = colors.normalize(own.get('fill', ''))
        if child is not element and own.get('mix-blend-mode', 'normal') != 'normal':
            found.append(Finding(path, child.line, 'inks', 'only the plate group may blend its ink'))
        if ('fill' in own and own['fill'] not in ('none', 'inherit') and paint != ink
                or own.get('stroke', 'none') != 'none'):
            found.append(Finding(path, child.line, 'inks', 'a plate may paint only its data-ink colour, without strokes'))
    return found


def _shapes(element: svg.Element, offset: geometry.Point) -> Tuple[geometry.Polygon, ...]:
    shapes = []
    descendants = list(svg.walk(element))
    if len(descendants) > 513:
        raise Refused('at most 512 elements per plate can be inspected')
    for child in descendants:
        own = _properties(child)
        if 'transform' in own and (child is not element or 'transform' in child.attrs.get('style', '')):
            raise Refused('only the plate transform attribute may move print geometry')
        if set(own) & {'clip-path', 'mask', 'filter', 'opacity', 'fill-opacity', 'display', 'visibility',
                       'animation', 'animation-name'}:
            raise Refused('plate geometry cannot be hidden, clipped, filtered or translucent')
        if child.tag in ('g', 'title', 'desc'):
            continue
        if _inherited(child, 'fill', 'black') == 'none':
            continue
        if set(_declarations(child.attrs.get('style', ''))) & {'x', 'y', 'width', 'height', 'cx', 'cy',
                                                              'r', 'rx', 'ry', 'd'}:
            raise Refused('geometry dimensions must be presentation attributes')
        shapes.append(geometry.polygon(child, offset))
    if not shapes:
        raise Refused('each plate needs visible supported geometry')
    return tuple(shapes)


def _overlaps(path: str, plates: List[Plate]) -> List[Finding]:
    found = []
    for index, plate in enumerate(plates):
        if plate.element.attrs.get('data-knockout') == 'true' and any(
                geometry.overlaps(a, b) for earlier in plates[:index] for a in earlier.shapes for b in plate.shapes):
            found.append(Finding(path, plate.element.line, 'knockout', 'knockout plate overlaps an earlier ink plate'))
    if len(plates) < 3:
        return found
    for plate in plates:
        for shape in plate.shapes:
            for point in geometry.samples(shape):
                count = sum(any(geometry.contains(s, point) for s in p.shapes) for p in plates)
                if count > 2:
                    return found + [Finding(path, plate.element.line, 'plates-per-area',
                                            'more than two plates overlap near ({:g}, {:g}) px'.format(*point))]
    return found
