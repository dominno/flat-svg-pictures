"""The object rules: a catalogue object is `<name>.svg` with a states table, and each state file `<name>--<state>.svg`
shares its canvas and floor line, names a state in the table, moves only when that state moves and shows its sign.
Pure."""
from __future__ import annotations

import json
import posixpath
from typing import Dict, List, Mapping, Optional, Tuple

from . import config, css, svg
from .findings import WARNING, Finding


def check(parsed: Mapping[str, svg.Element]) -> List[Finding]:
    groups: Dict[str, List[Tuple[str, svg.Element]]] = {}
    found: List[Finding] = []
    for path, root in sorted(parsed.items()):
        name = root.attrs.get('data-object')
        if name is None:
            continue
        stem = posixpath.basename(path)[:-len('.svg')] if path.endswith('.svg') else posixpath.basename(path)
        if stem != name and not stem.startswith(name + '--'):
            found.append(Finding(path, root.line, 'states', 'an object file is named {0}.svg or {0}--<state>.svg'
                                 .format(name)))
        groups.setdefault(name, []).append((path, root))
    for name, members in sorted(groups.items()):
        found += _object(name, members)
    return found


def _object(name: str, members: List[Tuple[str, svg.Element]]) -> List[Finding]:
    base = next(((path, root) for path, root in members if posixpath.basename(path) == name + '.svg'), None)
    if base is None:
        return [Finding(path, root.line, 'states', 'lint {}.svg (the states table) together with its state files'
                        .format(name), WARNING) for path, root in members]
    states, problem = read_states(base[1])
    if problem:
        return [Finding(base[0], base[1].line, 'states', problem)]
    found: List[Finding] = []
    canvas = _canvas(base[1])
    for path, root in members:
        found += _member(path, root, states, canvas)
    return found


def read_states(root: svg.Element) -> Tuple[Dict[str, dict], str]:
    """The states table from the <metadata> JSON of a base object file, or a message saying what is wrong."""
    metadata = next((child.text for child in root.children if child.tag == 'metadata'), None)
    if metadata is None:
        return {}, 'the base file needs <metadata> with the states table (JSON)'
    try:
        states = json.loads(metadata).get('states')
    except (ValueError, AttributeError):
        return {}, 'the <metadata> is not a JSON object with "states"'
    if not isinstance(states, dict) or not states:
        return {}, 'the states table is empty'
    for state, row in states.items():
        if not isinstance(row, dict) or not isinstance(row.get('moves'), bool):
            return {}, 'state {} needs "moves": true or false'.format(state)
        if row.get('sign', '') not in config.SIGNS + ('',):
            return {}, 'state {} names the sign {!r}; signs are {}'.format(state, row.get('sign'),
                                                                          ', '.join(config.SIGNS))
    return states, ''


def _canvas(root: svg.Element) -> Tuple[str, ...]:
    return tuple(root.attrs.get(name, '') for name in ('width', 'height', 'data-floor', 'data-origin'))


def _member(path: str, root: svg.Element, states: Dict[str, dict], canvas: Tuple[str, ...]) -> List[Finding]:
    found = []
    if _canvas(root) != canvas or not all(canvas):
        found.append(Finding(path, root.line, 'states', 'every state file of one object keeps one canvas, floor '
                                                        'line and origin (width, height, data-floor, data-origin)'))
    state = root.attrs.get('data-state', '')
    row: Optional[dict] = states.get(state)
    if row is None:
        return found + [Finding(path, root.line, 'states', 'data-state="{}" is not in the states table ({})'.format(
            state, ', '.join(sorted(states))))]
    moves = bool(css.animations(svg.text_of(root, 'style')))
    if moves and not row['moves']:
        found.append(Finding(path, root.line, 'states', 'state {} is still: it never moves'.format(state)))
    if row['moves'] and not moves:
        found.append(Finding(path, root.line, 'states', 'state {} moves, but this file has no animation'.format(
            state), WARNING))
    sign = row.get('sign', '')
    if sign and not any(svg.inside_class(element, config.SIGN) and element.attrs.get('data-sign') == sign
                        for element in svg.walk(root)):
        found.append(Finding(path, root.line, 'states', 'state {} shows the {} sign: add <g class="sign" '
                                                        'data-sign="{}">'.format(state, sign, sign)))
    return found
