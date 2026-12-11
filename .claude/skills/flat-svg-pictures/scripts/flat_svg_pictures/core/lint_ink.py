"""Ink paint-order contracts: explicitly linked ground fills precede their outlines."""
from __future__ import annotations

import re
from typing import Dict, List, Mapping

from . import colors, css_selectors, draw, svg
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
    return found + _dashes(path, root, tokens, pack)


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


def _dashes(path: str, root: svg.Element, tokens: Mapping[str, str], pack: StylePack) -> List[Finding]:
    """Physical dash patterns carry one role; normalized draw masks are not physical dashes."""
    if pack.dash_role is None:
        return []
    allowed = {colors.normalize(tokens[name]) for name in pack.roles.get(pack.dash_role, ()) if name in tokens}
    styles = css_selectors.styles(svg.text_of(root, 'style'))
    resolved: Dict[svg.Element, Dict[str, str]] = {}
    found = []
    for element in svg.walk(root):
        inherited = resolved.get(element.parent, {}) if element.parent else {}
        own = {key: value for key, value in inherited.items() if key in ('stroke', 'stroke-dasharray')}
        own.update(css_selectors.own(element, styles))
        resolved[element] = own
        if element.tag not in ('path', 'line', 'polyline', 'polygon', 'circle', 'ellipse', 'rect'):
            continue
        pattern = own.get('stroke-dasharray', 'none').strip()
        paint = own.get('stroke', 'none').strip()
        token = re.fullmatch(r'var\(\s*--([\w-]+)\s*\)', paint)
        paint = tokens.get(token[1], paint) if token else paint
        if pattern in ('none', '0') or paint == 'none':
            continue
        # A continuous normalized path mask is emitted by draw, not a repeated broken branch.
        if pattern == '1' and element.tag == 'path' and element.attrs.get('pathLength') == '1':
            continue
        if colors.normalize(paint) not in allowed:
            found.append(Finding(path, element.line, 'ink-dashes',
                                 'patterned dashes must use the {} role'.format(pack.dash_role)))
    # Do not silently accept selectors whose dash effect cannot be resolved by this source checker.
    for selector, props in styles:
        if {'stroke', 'stroke-dasharray'} & props.keys() and not re.fullmatch(r'(?:[\w*#.-]+\s*)+', selector):
            if not re.fullmatch(r'\[data-ink-owner="[\w-]+"\]', selector):
                found.append(Finding(path, root.line, 'ink-dashes', 'cannot resolve dashed selector ' + selector))
    return found
