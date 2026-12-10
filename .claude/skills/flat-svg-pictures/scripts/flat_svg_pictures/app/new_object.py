"""Use case: new-object. Write the base file of a catalogue object, or one state file on the base file's canvas."""
from __future__ import annotations

import posixpath
from dataclasses import dataclass
from typing import Optional, Tuple

from ..core import lint_objects, objects, svg
from ..core.errors import Refused
from ..port import files, tokens

DEFAULT_SIDE = 96
FLOOR_MARGIN = 8  # px below the floor line, room for the contact shadow


@dataclass(frozen=True)
class Created:
    path: str
    state: str
    material: str
    canvas: Tuple[int, int, int, int]  # width, height, floor line y, origin x


def run(name: str, folder: str, what: str, state: str, size: Optional[Tuple[int, int]], floor: Optional[int],
        origin: Optional[int], material: Optional[str], tokens_path: str) -> Created:
    objects.validate_name(name)
    palette = tokens.use().load(tokens_path)
    chosen = objects.choose_material(palette, material).name
    states = None
    if state == 'idle':
        width, height = size or (DEFAULT_SIDE, DEFAULT_SIDE)
        canvas = (width, height, height - FLOOR_MARGIN if floor is None else floor,
                  width // 2 if origin is None else origin)
        path = posixpath.join(folder, name + '.svg')
    else:
        canvas, states = _base(folder, name, state)
        path = posixpath.join(folder, '{}--{}.svg'.format(name, state))
    if files.use().exists(path):
        raise Refused('{} exists: edit it, or pick another name'.format(path))
    spec = objects.ObjectSpec(name, what, canvas[0], canvas[1], canvas[2], canvas[3], chosen, state)
    files.use().write_text(path, objects.render(spec, palette, states))
    return Created(path, state, chosen, canvas)


def _base(folder: str, name: str, state: str) -> Tuple[Tuple[int, int, int, int], dict]:
    """The canvas and the states table of the object's base file."""
    path = posixpath.join(folder, name + '.svg')
    if not files.use().exists(path):
        raise Refused('write the base file first (new-object {} without --state): a state file takes its canvas and '
                      'states table from {}'.format(name, path))
    root = svg.parse(files.use().read_text(path))
    states, problem = lint_objects.read_states(root)
    if problem:
        raise Refused('{}: {}'.format(path, problem))
    if state not in states:
        raise Refused('state {!r} is not in the states table of {} ({}); add it there first'.format(
            state, path, ', '.join(sorted(states))))
    canvas = tuple(int(svg.number(root.attrs.get(key))) for key in ('width', 'height', 'data-floor', 'data-origin'))
    return (canvas[0], canvas[1], canvas[2], canvas[3]), states
