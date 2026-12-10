"""A small, strict reader for the SVG files the skill writes: elements, attributes, text and line numbers.

Pure: it parses text it is given. It does not resolve entities beyond the five XML ones and numeric references, does
not fetch anything and does not support DTDs, which hand-written SVG pictures never need.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, Iterator, List, Optional, Set

from .errors import Refused

TOKEN = re.compile(r'<!--.*?-->|<!\[CDATA\[(?P<cdata>.*?)\]\]>|<\?.*?\?>|<!DOCTYPE[^>]*>'
                   r'|<(?P<close>/)?(?P<tag>[A-Za-z_][\w:.-]*)(?P<attrs>(?:\s+[^\s=/>]+\s*=\s*(?:"[^"]*"|\'[^\']*\'))*)'
                   r'\s*(?P<empty>/)?>', re.S)
ATTRIBUTE = re.compile(r'([^\s=/>]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')')
ENTITY = re.compile(r'&(#x[0-9a-fA-F]+|#\d+|lt|gt|amp|quot|apos);')
NAMED = {'lt': '<', 'gt': '>', 'amp': '&', 'quot': '"', 'apos': "'"}
SCALE = re.compile(r'scale\(\s*([-+\d.eE]+)(?:[\s,]+([-+\d.eE]+))?\s*\)')


@dataclass(eq=False)
class Element:
    tag: str
    attrs: Dict[str, str]
    line: int
    parent: Optional['Element'] = None
    children: List['Element'] = field(default_factory=list)
    text: str = ''


def unescape(text: str) -> str:
    def replace(match) -> str:
        name = match.group(1)
        if name.startswith('#x'):
            return chr(int(name[2:], 16))
        if name.startswith('#'):
            return chr(int(name[1:]))
        return NAMED[name]
    return ENTITY.sub(replace, text)


def parse(text: str) -> Element:
    """The root element of text; Refused when the text is not exactly one well-formed element."""
    stack: List[Element] = []
    root: Optional[Element] = None
    position = 0
    for match in TOKEN.finditer(text):
        _text_between(stack, text[position:match.start()])
        position = match.end()
        if match.group('cdata') is not None:
            _add_text(stack, match.group('cdata'))
        elif match.group('tag'):
            root = _tag(stack, match, text.count('\n', 0, match.start()) + 1, root)
    _text_between(stack, text[position:])
    if stack or root is None:
        raise Refused('not well-formed: {}'.format('<{}> is never closed'.format(stack[-1].tag) if stack
                                                   else 'no element found'))
    return root


def _tag(stack: List[Element], match, line: int, root: Optional[Element]) -> Optional[Element]:
    tag = match.group('tag')
    if match.group('close'):
        if not stack or stack[-1].tag != tag:
            raise Refused('not well-formed: line {} closes <{}> that is not open'.format(line, tag))
        stack.pop()
        return root
    if root is not None and not stack:
        raise Refused('not well-formed: line {} starts a second root element'.format(line))
    element = Element(tag, _attributes(match.group('attrs'), line), line, stack[-1] if stack else None)
    if stack:
        stack[-1].children.append(element)
    if not match.group('empty'):
        stack.append(element)
    return root or element


def _attributes(text: str, line: int) -> Dict[str, str]:
    found: Dict[str, str] = {}
    for name, double, single in ATTRIBUTE.findall(text):
        if name in found:
            raise Refused('not well-formed: line {} repeats the attribute {}'.format(line, name))
        found[name] = unescape(double or single)
    return found


def _text_between(stack: List[Element], text: str) -> None:
    if not stack:
        if text.strip():
            raise Refused('not well-formed: text outside the root element: {!r}'.format(text.strip()[:40]))
        return
    if '<' in text:
        raise Refused('not well-formed: a "<" that starts no tag near {!r}'.format(text.strip()[:40]))
    _add_text(stack, unescape(text))


def _add_text(stack: List[Element], text: str) -> None:
    if stack:
        stack[-1].text += text


def walk(element: Element) -> Iterator[Element]:
    yield element
    for child in element.children:
        yield from walk(child)


def ancestors(element: Element) -> Iterator[Element]:
    current = element.parent
    while current is not None:
        yield current
        current = current.parent


def classes(element: Element) -> Set[str]:
    return set(element.attrs.get('class', '').split())


def inside_class(element: Element, name: str) -> bool:
    """Whether the element or one of its ancestors has the class name."""
    return name in classes(element) or any(name in classes(parent) for parent in ancestors(element))


def own_scale(element: Element) -> float:
    """The product of the scale() factors in the element's own transform attribute (the x factor)."""
    factor = 1.0
    for match in SCALE.finditer(element.attrs.get('transform', '')):
        factor *= float(match.group(1))
    return factor


def total_scale(element: Element) -> float:
    """The scale the element is drawn at: its own and every ancestor's."""
    factor = own_scale(element)
    for parent in ancestors(element):
        factor *= own_scale(parent)
    return factor


def scale_in_object(element: Element) -> float:
    """The scale the element is drawn at inside its placed object: like total_scale, but stopping below the nearest
    ancestor (or self) marked with data-class, whose placement scale belongs to the view, not to the drawing."""
    if 'data-class' in element.attrs:
        return 1.0
    factor = own_scale(element)
    for parent in ancestors(element):
        if 'data-class' in parent.attrs:
            break
        factor *= own_scale(parent)
    return factor


def number(text: Optional[str], default: float = 0.0) -> float:
    """A length attribute as a number (a px unit allowed); default when absent or not a number."""
    if text is None:
        return default
    try:
        return float(text.strip().rstrip('px') or default)
    except ValueError:
        return default


def text_of(root: Element, tag: str) -> str:
    """The joined text of every element with this tag (all <style> blocks, say)."""
    return '\n'.join(element.text for element in walk(root) if element.tag == tag)
