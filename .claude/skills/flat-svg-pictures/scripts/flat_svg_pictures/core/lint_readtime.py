"""Caption reading time from the timeline's explicit opacity keyframes. Pure source checks."""
from __future__ import annotations

import math
import re
from typing import Dict, List, Optional, Tuple

from . import config, css, svg
from .findings import Finding
from .stylepack import StylePack

Window = Tuple[float, float]
COMPOUND = re.compile(r'(?:[A-Za-z_][\w-]*|\*)?(?:[.#][A-Za-z_][\w-]*)*')
PART = re.compile(r'([.#])([A-Za-z_][\w-]*)')


def check(path: str, root: svg.Element, pack: StylePack) -> List[Finding]:
    style = svg.text_of(root, 'style')
    frames = css.keyframes(style)
    tracks = [(animation, windows) for animation in css.animations(style)
              for windows in [_windows(frames.get(animation.name, []), animation.duration)]
              if windows is not None]
    if not tracks:
        return []
    found = []
    for caption in svg.walk(root):
        if caption.tag != 'text' or not svg.inside_class(caption, config.CAPTIONS):
            continue
        words = sum(bool(re.search(r'\w', word)) for node in svg.walk(caption) for word in node.text.split())
        if not words:
            continue
        required = max(config.MIN_READ_HOLD, words / pack.read_rate + pack.read_pad)
        holds = _holds(caption, tracks)
        if holds and min(holds) < required - 1e-9:
            hold = min(holds)
            name = next((node.attrs['id'] for node in [caption] + list(svg.ancestors(caption))
                         if 'id' in node.attrs), '<text> at line {}'.format(caption.line))
            found.append(Finding(path, caption.line, 'readtime',
                                 'caption {}: hold {:.2f} s; required {:.2f} s; shortfall {:.2f} s'.format(
                                     name, hold, required, required - hold)))
    return found


def _holds(caption: svg.Element, tracks: List[Tuple[css.Animation, List[Window]]]) -> List[float]:
    # Timeline reactions share a duration and clock. Intersect ancestor/child windows: both must be opaque.
    periods: Dict[float, List[Window]] = {}
    for animation, windows in tracks:
        if not any(_matches(node, animation.selector) for node in [caption] + list(svg.ancestors(caption))):
            continue
        previous = periods.get(animation.duration, [(0.0, animation.duration)])
        periods[animation.duration] = [(max(a, c), min(b, d)) for a, b in previous for c, d in windows
                                       if max(a, c) < min(b, d)]
    return [min((end - start for start, end in windows), default=0.0) for windows in periods.values()]


def _windows(stops: List[css.Stop], duration: float) -> Optional[List[Window]]:
    """Opaque plateaus in seconds, excluding fade intervals; None means no opacity reveal to inspect."""
    if not math.isfinite(duration) or duration <= 0:
        return None
    points = [(stop.at, value) for stop in stops for value in [_opacity(stop.declarations)] if value is not None]
    if not points or len({value for _, value in points}) == 1:
        return None
    windows: List[Window] = []
    for (a, before), (b, after) in zip(points, points[1:]):
        if before == after == 1 and 0 <= a < b <= 100:
            start, end = a / 100 * duration, b / 100 * duration
            if windows and abs(windows[-1][1] - start) < 1e-9:
                windows[-1] = (windows[-1][0], end)
            else:
                windows.append((start, end))
    return windows


def _opacity(declarations: str) -> Optional[float]:
    values = [value.strip() for name, value in (part.split(':', 1) for part in declarations.split(';')
                                               if ':' in part) if name.strip().lower() == 'opacity']
    if not values:
        return None
    try:
        word = values[-1]
        value = float(word.rstrip('%')) / (100 if word.endswith('%') else 1)
    except ValueError:
        return None
    return min(1.0, max(0.0, value)) if math.isfinite(value) else None


def _matches(element: svg.Element, selector: str) -> bool:
    return any(_chain(element, re.findall(r'[^\s>]+|>', part.strip())) for part in selector.split(','))


def _chain(element: svg.Element, parts: List[str]) -> bool:
    if not parts or not _compound(element, parts[-1]):
        return False
    remaining = parts[:-1]
    if not remaining:
        return True
    if remaining[-1] == '>':
        return element.parent is not None and _chain(element.parent, remaining[:-1])
    return any(_chain(parent, remaining) for parent in svg.ancestors(element))


def _compound(element: svg.Element, selector: str) -> bool:
    if not selector or not COMPOUND.fullmatch(selector):
        return False
    tag = re.match(r'^[A-Za-z_][\w-]*', selector)
    if tag and tag.group() != element.tag:
        return False
    return all(name in svg.classes(element) if kind == '.' else element.attrs.get('id') == name
               for kind, name in PART.findall(selector))
