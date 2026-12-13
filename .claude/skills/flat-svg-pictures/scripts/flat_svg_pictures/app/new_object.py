"""Use case: new-object. Write the base file of a catalogue object, or one state file on the base file's canvas."""
from __future__ import annotations

import posixpath
from dataclasses import dataclass
from typing import Mapping, Optional, Tuple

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


def run(name: str, folder: str, what: Optional[str], state: str, size: Optional[Tuple[int, int]],
        floor: Optional[int], origin: Optional[int], material: Optional[str], tokens_path: str) -> Created:
    """The base file (state idle) from `what` and `material`; any other state copies the base file's canvas, desc
    and drawing, refusing a `what` or `material` that differs from it."""
    objects.validate_name(name)
    palette = tokens.use().load(tokens_path)
    if state != 'idle':
        return _state_file(name, folder, what, state, material, palette)
    chosen = objects.choose_material(palette, material).name
    width, height = size or (DEFAULT_SIDE, DEFAULT_SIDE)
    canvas = (width, height, height - FLOOR_MARGIN if floor is None else floor,
              width // 2 if origin is None else origin)
    path = _free(posixpath.join(folder, name + '.svg'))
    spec = objects.ObjectSpec(name, what or '', canvas[0], canvas[1], canvas[2], canvas[3], chosen, state)
    files.use().write_text(path, objects.render(spec, palette))
    return Created(path, state, chosen, canvas)


def _state_file(name: str, folder: str, what: Optional[str], state: str, material: Optional[str],
                palette: Mapping[str, str]) -> Created:
    base_path = posixpath.join(folder, name + '.svg')
    if not files.use().exists(base_path):
        raise Refused('write the base file first (new-object {} without --state): a state file takes its canvas, '
                      'states table, desc and drawing from {}'.format(name, base_path))
    text = files.use().read_text(base_path)
    root = svg.parse(text)
    states, problem = lint_objects.read_states(root)
    if problem:
        raise Refused('{}: {}'.format(base_path, problem))
    if state not in states:
        raise Refused('state {!r} is not in the states table of {} ({}); add it there first'.format(
            state, base_path, ', '.join(sorted(states))))
    canvas = tuple(int(svg.number(root.attrs.get(key))) for key in ('width', 'height', 'data-floor', 'data-origin'))
    path = _free(posixpath.join(folder, '{}--{}.svg'.format(name, state)))
    drawn = objects.render_state(text, state, states[state], palette, what, material)
    files.use().write_text(path, drawn.text)
    return Created(path, state, drawn.material, (canvas[0], canvas[1], canvas[2], canvas[3]))


def _free(path: str) -> str:
    if files.use().exists(path):
        raise Refused('{} exists: edit it, or pick another name'.format(path))
    return path
