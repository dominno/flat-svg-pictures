"""Camera grammar, world/screen separation, fixed ink widths and bounded transform stops."""
from __future__ import annotations

import json
import re
from typing import List, Set

from . import camera, config, css, css_selectors, svg
from .errors import Refused
from .findings import Finding
from .stylepack import StylePack

MARKER = re.compile(r'/\* camera:([a-z][a-z0-9-]*) (.*?) \*/', re.S)
TRANSFORM = re.compile(r'transform:\s*translate\(([-+\d.eE]+)px,\s*([-+\d.eE]+)px\)\s*scale\(([-+\d.eE]+)\)')
DRAWING = ('path', 'rect', 'circle', 'ellipse', 'line', 'polyline', 'polygon', 'use', 'text')


def layout(root: svg.Element, name: str) -> List[Finding]:
    world, screen = name + '-camera', name + '-screen'
    elements = list(svg.walk(root))
    worlds = [e for e in elements if world in svg.classes(e)]
    screens = [e for e in elements if screen in svg.classes(e)]
    found = []
    if len(worlds) != 1 or worlds[0].tag != 'g':
        found.append(Finding('', root.line, 'camera', '{} needs exactly one world <g>'.format(world)))
    if len(screens) != 1 or screens[0].tag != 'g':
        found.append(Finding('', root.line, 'camera', '{} needs exactly one screen <g>'.format(screen)))
    for element in elements:
        if not svg.inside_class(element, world):
            continue
        if element.tag == 'text' or svg.classes(element) & {'captions', 'ui', screen}:
            found.append(Finding('', element.line, 'camera', 'captions and UI must stay outside ' + world))
    for element in worlds:
        if svg.inside_class(element, screen):
            found.append(Finding('', element.line, 'camera', 'world and screen groups must be separate'))
    return found


def validate(document: str, name: str) -> None:
    found = layout(svg.parse(document), name)
    if found:
        raise Refused('camera: ' + found[0].message)


def check(path: str, root: svg.Element, pack: StylePack) -> List[Finding]:
    style = svg.text_of(root, 'style')
    frames = css.keyframes(style)
    names = {cls[:-7] for e in svg.walk(root) for cls in svg.classes(e) if cls.endswith('-camera')}
    animations = css.animations(style)
    names.update(c[:-7] for a in animations for c in a.classes if c.endswith('-camera'))
    found = []
    for name in sorted(names):
        found += layout(root, name)
        used: Set[str] = set()
        for animation in animations:
            if not _targets(animation, name, root):
                continue
            stops = frames.get(animation.name, [])
            maximum = min(config.MAX_STOPS, pack.limits.max_stops)
            if len(stops) > maximum:
                found.append(Finding('', root.line, 'camera', 'camera has {} stops; at most {}'.format(
                    len(stops), maximum)))
            try:
                used.update(_moves(style, name, animation, stops))
            except Refused as problem:
                found.append(Finding('', root.line, 'camera', str(problem)))
        if not any(_targets(a, name, root) for a in animations):
            used.add('hold')
        for move in sorted(used - pack.camera.keys()):
            found.append(Finding('', root.line, 'camera', '{} move is not allowed by style {}'.format(move, pack.slug)))
        if pack.family == 'ink':
            found += _ink(root, name)
    return [Finding(path, f.line, f.rule, f.message) for f in found]


def _targets(animation: css.Animation, name: str, root: svg.Element) -> bool:
    return name + '-camera' in animation.classes or any(
        css_selectors._matches(e, selector.strip()) for e in svg.walk(root)
        if name + '-camera' in svg.classes(e) for selector in animation.selector.split(','))


def _moves(style: str, name: str, animation: css.Animation, stops: List[css.Stop]):
    markers = [body for owner, body in MARKER.findall(style) if owner == name]
    if len(markers) > 1:
        raise Refused('camera: repeated camera metadata for ' + name)
    if markers:
        try:
            keys = camera.parse(json.loads(markers[0]), animation.duration)
        except (ValueError, Refused) as problem:
            raise Refused('camera: invalid camera metadata for {}: {}'.format(name, problem))
        expected = css.keyframes(camera.stylesheet(name, keys, animation.duration))[name + '-camera']
        if stops != expected:
            raise Refused('camera: keyframes differ from camera metadata; regenerate the timeline')
    else:
        rows = []
        for stop in stops:
            match = TRANSFORM.search(stop.declarations)
            if not match:
                raise Refused('camera: use translate(xpx, ypx) scale(zoom) keyframes or generated camera CSS')
            x, y, zoom = map(float, match.groups())
            rows.append(dict(t=stop.at / 100 * animation.duration, x=x, y=y, zoom=zoom))
        keys = camera.parse(rows, animation.duration)
    return camera.moves(keys)


def _ink(root: svg.Element, name: str) -> List[Finding]:
    styles = css_selectors.styles(svg.text_of(root, 'style'))
    found = []
    for element in svg.walk(root):
        if element.tag not in DRAWING or not svg.inside_class(element, name + '-camera'):
            continue
        own = css_selectors.own(element, styles)
        stroke = next((p['stroke'] for p in (css_selectors.own(e, styles)
                      for e in (element, *svg.ancestors(element))) if p.get('stroke') not in (None, 'inherit')), 'none')
        if stroke != 'none' and own.get('vector-effect') != 'non-scaling-stroke':
            found.append(Finding('', element.line, 'camera',
                                 'ink inside the camera needs vector-effect="non-scaling-stroke" on each stroke'))
    return found
