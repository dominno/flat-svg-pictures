"""Resolve the small inline SVG/CSS vocabulary measured by look; fail closed on unknown paint geometry."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Mapping, Tuple
from . import colors, css, svg
from .errors import Refused
from .look_geometry import IDENTITY, Matrix, Point, apply, bounds, multiply, outline, transform

PAINT = {'rect', 'circle', 'ellipse', 'polygon', 'polyline', 'path'}
EXCLUDED = {'zone', 'ground', 'floor', 'shadow', 'veil', 'captions'}
INHERITED = {'fill', 'fill-opacity', 'visibility'}


@dataclass
class Shape:
    element: svg.Element
    points: List[Point]
    colour: str
    opacity: float


def declarations(text: str) -> Dict[str, str]:
    return {key.strip(): value.strip().replace('!important', '').strip()
            for part in text.split(';') if ':' in part for key, value in [part.split(':', 1)]}


def matches(element: svg.Element, selector: str) -> bool:
    """Type, id, class and descendant selectors; generated timeline selectors are simple classes."""
    if ',' in selector:
        return any(matches(element, part) for part in selector.split(','))
    if selector.strip() == ':root':
        return element.parent is None
    parts = selector.strip().split()
    if not parts or not _compound(element, parts[-1]):
        return False
    parent = element.parent
    for part in reversed(parts[:-1]):
        while parent is not None and not _compound(parent, part):
            parent = parent.parent
        if parent is None:
            return False
        parent = parent.parent
    return True


def _compound(element: svg.Element, selector: str) -> bool:
    owner = re.fullmatch(r'\[data-ink-owner="([\w-]+)"\]', selector)
    if owner:
        return element.attrs.get('data-ink-owner') == owner[1]
    if not re.fullmatch(r'(?:[\w*-]+)?(?:[.#][\w-]+)*', selector):
        raise Refused('look cannot resolve selector: ' + selector)
    tag = re.match(r'^[\w*-]+', selector)
    return ((not tag or tag[0] in ('*', element.tag))
            and all(name in svg.classes(element) for name in re.findall(r'\.([\w-]+)', selector))
            and all(name == element.attrs.get('id') for name in re.findall(r'#([\w-]+)', selector)))


def styles(root: svg.Element) -> Dict[svg.Element, Dict[str, str]]:
    blocks = list(css.blocks(css.strip_comments(svg.text_of(root, 'style'))))
    if any(prelude.startswith('@') and not prelude.startswith(('@keyframes', '@-webkit-keyframes'))
           and not css.REDUCED_MOTION.match(prelude) for prelude, _ in blocks):
        raise Refused('look cannot resolve conditional CSS outside reduced motion')
    rules = [(selector.strip(), declarations(body)) for prelude, body in blocks
             if not prelude.startswith('@') for selector in prelude.split(',')]
    result: Dict[svg.Element, Dict[str, str]] = {}
    for element in svg.walk(root):
        inherited = result.get(element.parent, {}) if element.parent else {}
        own = {key: value for key, value in inherited.items() if key in INHERITED}
        own.update({key: value for key, value in element.attrs.items() if key != 'style'})
        ranked = sorted(enumerate(rules), key=lambda row: (row[1][0].count('#'), row[1][0].count('.'),
                        len(re.findall(r'(?:^|\s)[a-zA-Z]', row[1][0])), row[0]))
        for _, (selector, values) in ranked:
            if matches(element, selector):
                own.update(values)
        own.update(declarations(element.attrs.get('style', '')))
        result[element] = own
    return result


def scene(root: svg.Element, tokens: Mapping[str, str]) -> Tuple[List[Shape], List[str]]:
    resolved = styles(root)
    shapes, problems = [], []
    matrices: Dict[svg.Element, Matrix] = {}
    opacity: Dict[svg.Element, float] = {}
    for element in svg.walk(root):
        own = resolved[element]
        if any(ancestor.tag in ('defs', 'clipPath', 'mask', 'pattern', 'symbol')
               for ancestor in [element]+list(svg.ancestors(element))):
            continue
        try:
            parent_matrix = matrices.get(element.parent, IDENTITY) if element.parent else IDENTITY
            matrix = multiply(parent_matrix, transform(own.get('transform', '')))
            matrices[element] = matrix
            opacity[element] = (opacity.get(element.parent, 1) if element.parent else 1)*float(own.get('opacity', '1'))
            if any(resolved[e].get('display') == 'none' for e in [element]+list(svg.ancestors(element))):
                continue
            if own.get('visibility') in ('hidden', 'collapse'):
                continue
            if element.tag in ('use', 'image', 'foreignObject'):
                raise Refused('look cannot resolve <{}>'.format(element.tag))
            if element.tag not in PAINT or excluded(element) or own.get('fill') == 'none':
                continue
            chain = [element]+list(svg.ancestors(element))
            if any(key in resolved[e] for key in ('clip-path', 'mask', 'filter') for e in chain):
                raise Refused('look cannot measure clipped, masked or filtered fills')
            colour = paint(own.get('fill', '#000000'), tokens)
            points = [apply(matrix, point) for point in outline(element)]
            alpha = opacity[element]*float(own.get('fill-opacity', '1'))
            if len(colour) == 9:
                alpha *= int(colour[7:], 16)/255
            if not 0 <= alpha <= 1:
                raise Refused('opacity must be finite and in 0..1')
            x,y,r,b = bounds(points)
            if r > x and b > y:
                shapes.append(Shape(element, points, colour, alpha))
        except (Refused, ValueError, OverflowError) as problem:
            problems.append('line {}: {}'.format(element.line, problem))
    return shapes, problems


def excluded(element: svg.Element) -> bool:
    return any(svg.classes(e) & EXCLUDED or e.attrs.get('data-role') == 'ground'
               for e in [element]+list(svg.ancestors(element)))


def paint(value: str, tokens: Mapping[str, str]) -> str:
    match = re.fullmatch(r'var\(\s*--([\w-]+)\s*\)', value)
    colour = colors.normalize(tokens.get(match[1], '') if match else value)
    if not colour or not colour.startswith('#') or colour not in tokens.values():
        raise Refused('look fill needs a known hex/rgb token colour: ' + value)
    return colour
