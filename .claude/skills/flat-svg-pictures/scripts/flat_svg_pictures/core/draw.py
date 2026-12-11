"""One-shot, ordered drawing reveals for normalized ink paths. Pure CSS, no script."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import List

from . import config, css, svg
from .errors import Refused
from .findings import Finding
from .stroke import ID


@dataclass(frozen=True)
class Draw:
    id: str
    t0: float
    d: float


def parse(rows, duration: float) -> List[Draw]:
    if not isinstance(rows, list) or not rows:
        raise Refused('draw: expected a nonempty list of {id, t0, d}')
    if len(rows) > config.MAX_KEYFRAMES:
        raise Refused('draw: at most {} paths per timeline'.format(config.MAX_KEYFRAMES))
    result: List[Draw] = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'id', 't0', 'd'}:
            raise Refused('draw: each entry needs exactly id, t0 and d')
        name = row['id']
        if not isinstance(name, str) or not ID.fullmatch(name):
            raise Refused('draw id: expected lowercase words joined by hyphens')
        t0, d = _seconds(row['t0']), _seconds(row['d'])
        if t0 < 0 or d < config.MIN_STROKE or t0 + d > duration:
            raise Refused('draw {}: need t0 >= 0, d >= 1/3 s and t0 + d <= duration'.format(name))
        if any(item.id == name for item in result):
            raise Refused('draw ids must be unique')
        if result and t0 < result[-1].t0 + result[-1].d:
            raise Refused('draw entries must be in time order without overlap')
        result.append(Draw(name, t0, d))
    return result


def _seconds(value) -> float:
    if type(value) not in (int, float):
        raise Refused('draw times must be finite numbers of seconds')
    try:
        number = float(value)
    except OverflowError:
        raise Refused('draw times must be finite numbers of seconds')
    if not math.isfinite(number):
        raise Refused('draw times must be finite numbers of seconds')
    return number


def stylesheet(name: str, rows: List[Draw]) -> str:
    blocks, selectors = [], []
    for index, row in enumerate(rows):
        selector = '#{0}, [data-ink-owner="{0}"]'.format(row.id)
        animation = '{}-draw-{}'.format(name, index)
        selectors.append(selector)
        blocks += [('{0} {{ stroke-dasharray: 1; stroke-dashoffset: 0; '
                    'animation: {1} {2:.12g}s ease-in-out {3:.12g}s both }}').format(
                        selector, animation, row.d, row.t0),
                   '@keyframes {} {{ from {{ stroke-dashoffset: 1 }} to {{ stroke-dashoffset: 0 }} }}'.format(
                       animation)]
    if rows:
        blocks.append(('@media (prefers-reduced-motion: reduce) {{ {} {{ animation: none !important; '
                       'stroke-dasharray: 1; stroke-dashoffset: 0 !important }} }}').format(', '.join(selectors)))
    return '\n'.join(blocks)


def check_ids(path: str, root: svg.Element) -> List[Finding]:
    """Inspect ID selectors of dash-offset animations, including CSS produced without --into."""
    style = svg.text_of(root, 'style')
    frames = css.keyframes(style)
    found = []
    for animation in css.animations(style):
        if not any('stroke-dashoffset' in stop.declarations for stop in frames.get(animation.name, [])):
            continue
        for name in _selector_ids(animation.selector):
            matches = [element for element in svg.walk(root) if element.attrs.get('id') == name]
            if len(matches) != 1:
                found.append(Finding(path, root.line, 'draw-ids', 'draw id {} must exist exactly once'.format(name)))
            elif matches[0].tag != 'path' or matches[0].attrs.get('pathLength') != '1':
                found.append(Finding(path, matches[0].line, 'draw-ids',
                                     'draw id {} needs a path with pathLength="1"'.format(name)))
    return found


def _selector_ids(selector: str) -> List[str]:
    # Only #id selectors, never colours or # fragments inside quoted attribute values.
    return re.findall(r'#([A-Za-z_][\w-]*)', re.sub(r'\[[^\]]*\]', '', selector))


def validate(document: str, rows: List[Draw]) -> None:
    root = svg.parse(document)
    for row in rows:
        matches = [element for element in svg.walk(root) if element.attrs.get('id') == row.id]
        if len(matches) != 1 or matches[0].tag != 'path' or matches[0].attrs.get('pathLength') != '1':
            raise Refused('draw-ids: {} needs exactly one path with pathLength="1"'.format(row.id))
