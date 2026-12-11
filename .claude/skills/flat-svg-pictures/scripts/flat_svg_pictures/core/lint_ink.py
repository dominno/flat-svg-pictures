"""Ink paint-order contracts: explicitly linked ground fills precede their outlines."""
from __future__ import annotations

from typing import List, Mapping

from . import colors, draw, svg
from .findings import Finding
from .lint_profile import _inherited
from .stylepack import StylePack


def check(path: str, root: svg.Element, tokens: Mapping[str, str], pack: StylePack) -> List[Finding]:
    found = draw.check_ids(path, root)
    elements = list(svg.walk(root))
    ground = {colors.normalize(tokens[name]) for name in pack.roles.get('ground', ()) if name in tokens}
    for index, element in enumerate(elements):
        target = element.attrs.get('data-ink-fill-for')
        if target is not None:
            problem = _fill_problem(element, index, target, elements, ground)
            if problem:
                found.append(Finding(path, element.line, 'ink-order', problem))
        if element.tag == 'path' and _paint(element, 'stroke', 'none') is not None:
            if _paint(element, 'fill', '#000000') is not None:
                found.append(Finding(path, element.line, 'ink-order',
                                     'ink outlines need fill="none"; draw a linked ground fill first'))
    return found


def _paint(element: svg.Element, name: str, default: str):
    return colors.normalize(_inherited(element, name, default))


def _fill_problem(element: svg.Element, index: int, target: str, elements: List[svg.Element], ground: set) -> str:
    matches = [(at, item) for at, item in enumerate(elements) if item.attrs.get('id') == target]
    if len(matches) != 1:
        return 'data-ink-fill-for {} must name exactly one outline'.format(target)
    at, outline = matches[0]
    if at <= index:
        return 'ground fill must be painted before its outline {}'.format(target)
    if element.tag not in ('path', 'rect', 'circle', 'ellipse', 'polygon'):
        return 'data-ink-fill-for belongs on a filled shape'
    if _paint(element, 'fill', '#000000') not in ground or _paint(element, 'fill', '#000000') is None:
        return 'occlusion fill must use a token in the pack ground role'
    if _paint(element, 'stroke', 'none') is not None:
        return 'occlusion fill must have no stroke; draw the outline separately'
    if outline.tag != 'path' or _paint(outline, 'stroke', 'none') is None:
        return '{} must be a stroked path outline'.format(target)
    if _paint(outline, 'fill', '#000000') is not None:
        return '{} outline must have fill="none"'.format(target)
    return ''
