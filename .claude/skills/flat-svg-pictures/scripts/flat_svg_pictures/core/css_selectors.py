"""Source-level tag/id/class and descendant selectors shared by geometry and camera lint."""
from __future__ import annotations

import re
from typing import Dict, List, Tuple

from . import css, svg

Styles = List[Tuple[str, Dict[str, str]]]


def _declarations(text: str) -> Dict[str, str]:
    return {key.strip(): value.replace('!important', '').strip()
            for key, value in (part.split(':', 1) for part in text.split(';') if ':' in part)}


def styles(text: str) -> Styles:
    result: Styles = []
    for selector, body in css.blocks(css.strip_comments(text)):
        if '{' in body:
            result += styles(body)
        else:
            result.extend((part.strip(), _declarations(body)) for part in selector.split(','))
    return result


def _matches(element: svg.Element, selector: str) -> bool:
    """Simple tag/id/class compounds and descendant selectors; no browser cascade claim."""
    parts = selector.split()
    if not parts or not _compound(element, parts[-1]):
        return False
    ancestors = iter(svg.ancestors(element))
    return all(any(_compound(parent, part) for parent in ancestors) for part in reversed(parts[:-1]))


def _compound(element: svg.Element, selector: str) -> bool:
    if not re.fullmatch(r'(?:[\w*-]+)?(?:[.#][\w-]+)*', selector):
        return False
    tag = re.match(r'^[\w*-]+', selector)
    if tag and tag.group() not in ('*', element.tag):
        return False
    return all((name in svg.classes(element) if prefix == '.' else element.attrs.get('id') == name)
               for prefix, name in re.findall(r'([.#])([\w-]+)', selector))


def own(element: svg.Element, styles: Styles) -> Dict[str, str]:
    result = dict(element.attrs)
    applicable = [(selector, props) for selector, props in styles if _matches(element, selector)]
    # Stable sort preserves source order for equal specificity.
    applicable.sort(key=lambda pair: (pair[0].count('#'), pair[0].count('.'),
                                     len(re.findall(r'(?:^|\s)[a-zA-Z]', pair[0]))))
    for _, props in applicable:
        result.update(props)
    result.update(_declarations(element.attrs.get('style', '')))
    return result


