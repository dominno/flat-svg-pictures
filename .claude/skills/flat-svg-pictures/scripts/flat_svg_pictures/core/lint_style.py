"""The style rules: the root element, flat elements only, no outlines on bodies, token colours, translucency only in
shadows and veils, radius by on-screen size, text only in captions. Pure."""
from __future__ import annotations

from typing import Dict, Iterator, List, Set

from . import colors, config, css, svg
from .findings import Finding
from .rule_registry import ATTRIBUTE_FAMILIES, ELEMENT_FAMILIES
from .stylepack import FLAT, StylePack

PAINT_ATTRIBUTES = ('fill', 'stroke', 'stop-color', 'color', 'flood-color', 'lighting-color')
OPACITY = ('opacity', 'fill-opacity', 'stroke-opacity')


def check(path: str, root: svg.Element, allowed: Set[str], pack: StylePack = FLAT) -> List[Finding]:
    found = _root(path, root)
    for element in svg.walk(root):
        found += _element(path, root, element, allowed, pack)
    style = svg.text_of(root, 'style')
    literals = _ink_css_literals(style) if pack.family == 'ink' else colors.literals_in_css(style)
    for literal in literals:
        if colors.normalize(literal) not in allowed:
            found.append(Finding(path, _style_line(root), 'colour',
                                 '<style> paints {}, which is not a token colour'.format(literal)))
    return found


def _ink_css_literals(text: str) -> Iterator[str]:
    # Ink reveals use ID selectors: #face is an ID there, not a colour declaration.
    for _, body in css.blocks(css.strip_comments(text)):
        if '{' in body:
            yield from _ink_css_literals(body)
        else:
            yield from colors.literals_in_css(body)


def _root(path: str, root: svg.Element) -> List[Finding]:
    if root.tag != 'svg':
        return [Finding(path, root.line, 'root', 'the root element is <{}>, not <svg>'.format(root.tag))]
    problems = []
    width, height = root.attrs.get('width'), root.attrs.get('height')
    if width is None or height is None:
        problems.append('give the root a width and a height in px')
    elif ' '.join(root.attrs.get('viewBox', '').replace(',', ' ').split()) != '0 0 {} {}'.format(
            _plain(width), _plain(height)):
        problems.append('the viewBox must be "0 0 {} {}" (1 unit = 1 px at 1x)'.format(_plain(width), _plain(height)))
    if root.attrs.get('role') != 'img':
        problems.append('add role="img"')
    if not any(child.tag == 'title' and child.text.strip() for child in root.children):
        problems.append('add a <title> (the accessible name)')
    return [Finding(path, root.line, 'root', problem) for problem in problems]


def _plain(text: str) -> str:
    value = svg.number(text)
    return str(int(value)) if value == int(value) else str(value)


def _element(path: str, root: svg.Element, element: svg.Element, allowed: Set[str], pack: StylePack) -> List[Finding]:
    found: List[Finding] = []
    if _not_flat(element, pack):
        found.append(Finding(path, element.line, 'flat', '<{}> or a filter or mask paints depth or texture; draw '
                                                         'flat shapes'.format(element.tag)))
    paints = _paints(element)
    in_sign = svg.inside_class(element, config.SIGN)
    stroke = paints.get('stroke')
    if (stroke is not None and colors.normalize(stroke) is not None and not in_sign
            and not ('stroke' in pack.allow and pack.weights)):
        found.append(Finding(path, element.line, 'stroke', 'a stroke outlines a body; strokes belong only inside '
                                                           'a sign group'))
    for name, value in sorted(paints.items()):
        if name in PAINT_ATTRIBUTES and colors.is_literal(value) and colors.normalize(value) not in allowed:
            found.append(Finding(path, element.line, 'colour', '{}="{}" is not a token colour'.format(name, value)))
    if 'translucency' not in pack.allow and any(name in paints for name in OPACITY) and not (
                                                        svg.inside_class(element, config.SHADOW)
                                                        or svg.inside_class(element, config.VEIL)):
        found.append(Finding(path, element.line, 'opacity', 'translucency only in a shadow or veil group; use a '
                                                            'translucent token there'))
    if element.tag == 'rect':
        found += _radius(path, element)
    if element.tag == 'text':
        found += _text(path, root, element)
    return found


def _not_flat(element: svg.Element, pack: StylePack) -> bool:
    if element.tag in config.NOT_FLAT and ELEMENT_FAMILIES.get(element.tag) not in pack.allow:
        return True
    return any(name in element.attrs and family not in pack.allow for name, family in ATTRIBUTE_FAMILIES.items())


def _paints(element: svg.Element) -> Dict[str, str]:
    """Presentation attributes and inline style declarations of one element."""
    paints = {name: value for name, value in element.attrs.items() if name in PAINT_ATTRIBUTES + OPACITY}
    for declaration in element.attrs.get('style', '').split(';'):
        if ':' in declaration:
            name, value = declaration.split(':', 1)
            if name.strip() in PAINT_ATTRIBUTES + OPACITY:
                paints[name.strip()] = value.strip()
    return paints


def _radius(path: str, rect: svg.Element) -> List[Finding]:
    if any(svg.inside_class(rect, name) for name in (config.ZONE, config.SHADOW, config.SIGN, config.CAPTIONS)):
        return []
    scale = abs(svg.scale_in_object(rect))
    side = min(svg.number(rect.attrs.get('width')), svg.number(rect.attrs.get('height'))) * scale
    radius = svg.number(rect.attrs.get('rx', rect.attrs.get('ry'))) * scale
    expected = expected_radius(side)
    if abs(radius - expected) <= config.RADIUS_SLACK:
        return []
    return [Finding(path, rect.line, 'radius', 'a body {:g} px on its shorter side on screen takes a {:g} px radius, '
                                               'not {:g} (zones take class="zone")'.format(side, expected, radius))]


def expected_radius(side: float) -> float:
    """The corner radius in on-screen px for a body whose shorter side is `side` px on screen."""
    if side <= config.PILL_UP_TO:
        return side / 2
    for up_to, radius in config.RADIUS_STEPS:
        if side <= up_to:
            return radius
    return config.LARGE_RADIUS


def _text(path: str, root: svg.Element, element: svg.Element) -> List[Finding]:
    if 'data-object' in root.attrs:
        return [Finding(path, element.line, 'text', 'an object carries no text: its word stands beside it as live '
                                                    'text')]
    if not svg.inside_class(element, config.CAPTIONS):
        return [Finding(path, element.line, 'text', 'text belongs in a <g class="captions"> outside the drawing')]
    return []


def _style_line(root: svg.Element) -> int:
    return next((element.line for element in svg.walk(root) if element.tag == 'style'), root.line)
