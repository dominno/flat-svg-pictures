"""Opt-in, source-level unit arithmetic for counted pictograms; no new drawing family."""
from __future__ import annotations

import re
from typing import List, Optional

from . import svg
from .findings import Finding
from .stylepack import StylePack

RULE = 'pictogram-count'
INTEGER = re.compile(r'(?:0|[1-9][0-9]{0,11})\Z')
TRANSLATE = re.compile(r'translate\(\s*[-+]?\d+(?:\.\d+)?(?:[ ,]+[-+]?\d+(?:\.\d+)?)?\s*\)\Z')
SHAPES = frozenset(('path', 'rect', 'circle', 'ellipse', 'polygon'))


def check(path: str, root: svg.Element, pack: StylePack) -> List[Finding]:
    # Explicit opt-in preserves every existing flat finding, even on annotated SVGs.
    if not pack.rules.get(RULE, False):
        return []
    charts = [e for e in svg.walk(root) if 'data-count-unit' in e.attrs]
    if not charts:
        return [_finding(path, root, 'declare a counted chart with data-count-unit and data-count-total')]
    found: List[Finding] = []
    for chart in charts:
        found += _chart(path, root, chart)
        if any(e.tag in ('defs', 'symbol', 'clipPath', 'mask') or 'data-count-unit' in e.attrs
               for e in svg.ancestors(chart)):
            found.append(_finding(path, chart, 'counted charts must be visible drawing groups, never nested charts or definitions'))
    owned = {e for chart in charts for e in svg.walk(chart)}
    for element in svg.walk(root):
        if 'data-count-icon' in element.attrs and element not in owned:
            found.append(_finding(path, element, 'a counted icon must belong to a counted chart'))
    return found


def _chart(path: str, root: svg.Element, chart: svg.Element) -> List[Finding]:
    found: List[Finding] = []
    unit = _integer(chart.attrs.get('data-count-unit'))
    total = _integer(chart.attrs.get('data-count-total'))
    identity = chart.attrs.get('id', '')
    if chart.tag != 'g' or not identity or sum(e.attrs.get('id') == identity for e in svg.walk(root)) != 1:
        found.append(_finding(path, chart, 'a counted chart must be a group with a unique id'))
    if unit is None or unit == 0 or total is None:
        return found + [_finding(path, chart, 'unit must be a positive integer and total a nonnegative integer')]
    groups = [e for e in chart.children if 'data-count-value' in e.attrs]
    if any(e not in groups for e in chart.children):
        found.append(_finding(path, chart, 'chart contents must be declared category groups'))
    if set(chart.attrs) - {'id', 'data-count-unit', 'data-count-total', 'transform'}:
        found.append(_finding(path, chart, 'chart groups cannot override paint or visibility'))
    if not groups:
        found.append(_finding(path, chart, 'declare direct category groups with data-count-value'))
    values = [_integer(e.attrs.get('data-count-value')) for e in groups]
    if any(v is None for v in values) or sum(v or 0 for v in values) != total:
        found.append(_finding(path, chart, 'category values must be nonnegative integers adding up to the total'))
    signatures = []
    for group, value in zip(groups, values):
        found += _placement(path, root, group, {'id', 'data-count-value', 'transform'})
        icons = [e for e in group.children if 'data-count-icon' in e.attrs]
        if any(e not in icons for e in group.children):
            found.append(_finding(path, group, 'category contents must be declared counted icons'))
        if group.tag != 'g' or value != len(icons) * unit:
            found.append(_finding(path, group, 'category value must equal icon count times unit; no fractional icons'))
        found += _caption(path, root, chart, 'data-count-label', group.attrs.get('id', ''), value)
        for icon in icons:
            if not _glyph(icon):
                found.append(_finding(path, icon, 'icons need identical explicit filled geometry and translation-only placement'))
            signatures.append(_signature(icon))
    if signatures and any(s != signatures[0] for s in signatures[1:]):
        found.append(_finding(path, chart, 'every counted icon must have identical geometry and paint'))
    owned = {icon for group in groups for icon in group.children if 'data-count-icon' in icon.attrs}
    if any('data-count-icon' in e.attrs and e not in owned for e in svg.walk(chart)):
        found.append(_finding(path, chart, 'counted icons must be direct children of category groups'))
    found += _caption(path, root, chart, 'data-count-summary', identity, total)
    legends = _captions(root, chart, 'data-count-legend', identity)
    if len(legends) != 1 or not re.fullmatch(r'1 icon = ' + str(unit) + r' \S.*', _words(legends[0]) if legends else ''):
        found.append(_finding(path, chart, 'one outside legend must state "1 icon = {} <unit name>"'.format(unit)))
    return found


def _placement(path: str, root: svg.Element, group: svg.Element, allowed: set) -> List[Finding]:
    identity = group.attrs.get('id', '')
    if (set(group.attrs) - allowed or not identity
            or sum(e.attrs.get('id') == identity for e in svg.walk(root)) != 1
            or ('transform' in group.attrs and not TRANSLATE.fullmatch(group.attrs['transform']))):
        return [_finding(path, group, 'category groups need unique ids and translation-only placement, without paint or visibility overrides')]
    return []


def _integer(value: Optional[str]) -> Optional[int]:
    return int(value) if value is not None and INTEGER.fullmatch(value) else None


def _glyph(icon: svg.Element) -> bool:
    if icon.tag != 'g' or set(icon.attrs) - {'data-count-icon', 'transform'}:
        return False
    if 'transform' in icon.attrs and not TRANSLATE.fullmatch(icon.attrs['transform']):
        return False
    return bool(icon.children) and all(e.tag in SHAPES and not e.children and 'fill' in e.attrs
                                      and e.attrs['fill'] != 'none'
                                      and not (set(e.attrs) & {'style', 'class', 'id', 'transform', 'opacity',
                                                               'fill-opacity', 'display', 'visibility'})
                                      for e in icon.children)


def _signature(icon: svg.Element) -> tuple:
    return tuple((e.tag, tuple(sorted(e.attrs.items()))) for e in icon.children)


def _captions(root: svg.Element, chart: svg.Element, attribute: str, identity: str) -> List[svg.Element]:
    return [e for e in svg.walk(root) if identity and e.attrs.get(attribute) == identity and e.tag == 'text'
            and svg.inside_class(e, 'captions') and chart not in svg.ancestors(e)]


def _words(element: svg.Element) -> str:
    return ' '.join(' '.join(e.text for e in svg.walk(element)).split())


def _caption(path: str, root: svg.Element, chart: svg.Element, attribute: str,
             identity: str, value: Optional[int]) -> List[Finding]:
    captions = _captions(root, chart, attribute, identity)
    if len(captions) == 1 and re.match(str(value) + r'(?:\s|$)', _words(captions[0])):
        return []
    return [_finding(path, chart, '{} needs one outside caption beginning with its value {}'.format(attribute, value))]


def _finding(path: str, element: svg.Element, message: str) -> Finding:
    return Finding(path, element.line, RULE, message)
