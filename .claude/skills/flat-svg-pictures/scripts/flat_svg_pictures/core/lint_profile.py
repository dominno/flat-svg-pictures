"""Pack-specific declarations and budgets. This is a source check, not a browser CSS cascade."""
from __future__ import annotations

import math
import re
from typing import Dict, Iterator, List, Mapping, Set, Tuple

from . import colors, config, css, svg
from .findings import Finding
from .lint_style import PAINT_ATTRIBUTES
from .rule_registry import FEATURES
from .stylepack import StylePack

LENGTH = re.compile(r'^([+]?(?:\d+(?:\.\d*)?|\.\d+))(?:px)?$')


def check(path: str, root: svg.Element, tokens: Mapping[str, str], pack: StylePack) -> List[Finding]:
    found: List[Finding] = []
    used: Set[str] = set()
    for line, properties in _sources(root):
        used.update(_colours(properties))
        for feature in FEATURES:
            if feature in properties and feature not in pack.allow:
                found.append(Finding(path, line, 'features', '{} requires allow {!r} in the style pack'.format(
                    feature, feature)))
    if pack.family == 'ink' or ('stroke' in pack.allow and pack.weights):
        found += _weights(path, root, pack)
    found += _text_sizes(path, root, pack)
    return found + _palette(path, root.line, used, tokens, pack)


def _properties(element: svg.Element) -> Dict[str, str]:
    result = dict(element.attrs)
    result.update(_declarations(element.attrs.get('style', '')))
    return result


def _declarations(text: str) -> Dict[str, str]:
    pairs = (part.split(':', 1) for part in text.split(';') if ':' in part)
    return {name.strip(): value.replace('!important', '').strip() for name, value in pairs}


def _css_sources(text: str) -> Iterator[Dict[str, str]]:
    for _, body in css.blocks(css.strip_comments(text)):
        if '{' in body:
            yield from _css_sources(body)
        else:
            yield _declarations(body)


def _sources(root: svg.Element) -> Iterator[Tuple[int, Dict[str, str]]]:
    for element in svg.walk(root):
        yield element.line, _properties(element)
        if element.tag == 'style':
            for properties in _css_sources(element.text):
                yield element.line, properties


def _colours(properties: Mapping[str, str]) -> Set[str]:
    return {colour for name in PAINT_ATTRIBUTES if name in properties
            for colour in (colors.normalize(properties[name]),) if colour is not None}


def _palette(path: str, line: int, used: Set[str], tokens: Mapping[str, str], pack: StylePack) -> List[Finding]:
    found = []
    if pack.roles:
        names = {name for role in pack.roles.values() for name in role}
        missing = sorted(names - tokens.keys())
        if missing:
            found.append(Finding(path, line, 'roles', 'role tokens are missing: {}'.format(', '.join(missing))))
        outside = used - {tokens[name] for name in names if name in tokens}
        if outside:
            found.append(Finding(path, line, 'roles', 'colours outside the pack roles: {}'.format(
                ', '.join(sorted(outside)))))
    accents = used & {tokens[name] for name in pack.roles.get('accent', ()) if name in tokens}
    for rule, count, maximum in (('inks', len(used), None if pack.family == 'print' else pack.limits.max_inks),
                                 ('accents', len(accents), pack.max_accents)):
        if maximum is not None and count > maximum:
            found.append(Finding(path, line, rule, '{} distinct {}; at most {} in style {}'.format(
                count, rule, maximum, pack.slug)))
    return found


def _inherited(element: svg.Element, name: str, default: str) -> str:
    for current in (element, *svg.ancestors(element)):
        properties = _properties(current)
        if name in properties and properties[name] != 'inherit':
            return properties[name]
    return default


def _px(value: str) -> float:
    match = LENGTH.fullmatch(value.strip())
    return float(match.group(1)) if match else math.nan


def _weights(path: str, root: svg.Element, pack: StylePack) -> List[Finding]:
    found = []
    for element in svg.walk(root):
        own = _properties(element)
        if (not {'stroke', 'stroke-width'} & own.keys()
                or (pack.family != 'ink' and svg.inside_class(element, config.SIGN))):
            continue
        if ((pack.family == 'ink' and 'stroke-width' in own)
                or colors.normalize(_inherited(element, 'stroke', 'none')) is not None):
            width = _inherited(element, 'stroke-width', '1')
            found += _weight(path, element.line, width, pack)
    for element in svg.walk(root):
        if element.tag == 'style':
            for properties in _css_sources(element.text):
                if 'stroke-width' in properties or colors.normalize(properties.get('stroke', 'none')) is not None:
                    found += _weight(path, element.line, properties.get('stroke-width', '1'), pack)
    return found


def _weight(path: str, line: int, value: str, pack: StylePack) -> List[Finding]:
    if any(abs(_px(value) - width) < 1e-9 for width in pack.weights):
        return []
    rule = 'weights' if pack.family == 'ink' else 'stroke'
    return [Finding(path, line, rule, 'stroke-width="{}" must be one of {} px in style {}'.format(
        value, ', '.join('{:g}'.format(width) for width in pack.weights), pack.slug))]


def _text_sizes(path: str, root: svg.Element, pack: StylePack) -> List[Finding]:
    limits = pack.limits
    if limits.min_text_px is None and limits.max_text_px is None:
        return []
    # Check declared sizes, including CSS, rather than pretending to resolve stylesheet selectors.
    sizes = [(line, properties['font-size']) for line, properties in _sources(root) if 'font-size' in properties]
    found = []
    for line, value in sizes:
        size = _px(value)
        if (not math.isfinite(size) or (limits.min_text_px is not None and size < limits.min_text_px)
                or (limits.max_text_px is not None and size > limits.max_text_px)):
            found.append(Finding(path, line, 'text-size', 'font-size="{}" is outside the pack limits '
                                                        '({} to {} px)'.format(value, limits.min_text_px,
                                                                              limits.max_text_px)))
    for element in svg.walk(root):
        if element.tag == 'text' and not sizes:
            found.append(Finding(path, element.line, 'text-size', 'declare font-size in px when the pack sets '
                                                                'text size limits'))
    return found
