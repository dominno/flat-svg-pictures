"""new-object: the starting file of one catalogue object, already true to the style rules. Pure."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Dict, List, Mapping, Optional

from . import config, signs, svg
from .errors import Refused
from .lint_style import expected_radius
from .markup import escape

NAME = re.compile(r'^[a-z][a-z0-9]*(-[a-z0-9]+)*$')
MIN_SIDE, MAX_SIDE = 16, 1024
LIP, HIGHLIGHT = 3, 3  # px: the shade showing under the base tone, and the highlight strip's height
MOTION = ('  <style>.motion { animation: sway 1.6s ease-in-out infinite } @keyframes sway { 0%, 100% { transform: '
          'translateY(0) } 50% { transform: translateY(-2px) } } @media (prefers-reduced-motion: reduce) { * { '
          'animation: none !important } }</style>')
TOKENS_NOTE = re.compile(r'<!-- Tokens: ([\w-]+),')  # the material line render() writes into a base file


@dataclass(frozen=True)
class ObjectSpec:
    name: str
    what: str  # one sentence: what the object shows
    width: int
    height: int
    floor: int  # y of the floor line the object stands on
    origin: int  # x of the anchor on the floor line
    material: str  # token name of the base tone; <material>-shade and <material>-light must exist
    state: str = 'idle'


@dataclass(frozen=True)
class Material:
    name: str
    base: str
    shade: str
    light: str


def validate_name(name: str) -> str:
    if not NAME.match(name):
        raise Refused('object name {!r}: use lowercase letters and digits in words joined by single hyphens, '
                      'starting with a letter (cargo-box)'.format(name))
    return name


def choose_material(tokens: Mapping[str, str], wanted: Optional[str]) -> Material:
    """The material token with its -shade and -light tones: the one named, else the first that has both."""
    names = [wanted] if wanted else sorted(name for name in tokens if not name.startswith(('sign-', 'zone-')))
    for name in names:
        if name in tokens and name + '-shade' in tokens and name + '-light' in tokens:
            return Material(name, tokens[name], tokens[name + '-shade'], tokens[name + '-light'])
    raise Refused('no material {}: the tokens need <name>, <name>-shade and <name>-light'.format(
        repr(wanted) if wanted else 'with three tones'))


def states_table() -> dict:
    return {name: {'moves': moves, 'sign': sign, 'look': look} for name, moves, sign, look in config.DEFAULT_STATES}


def render(spec: ObjectSpec, tokens: Mapping[str, str], states: Optional[Dict[str, dict]] = None) -> str:
    """The object file for spec: a contact shadow, a three-tone body, the state's sign and, for a moving state, an
    eased motion in place with its reduced-motion rule. The base file (state idle) carries the states table."""
    _check(spec, tokens)
    material = choose_material(tokens, spec.material)
    table = states if states is not None else states_table()
    row = table.get(spec.state, {'moves': False, 'sign': ''})
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="{0.width}" height="{0.height}" '
             'viewBox="0 0 {0.width} {0.height}" role="img" data-object="{0.name}" data-state="{1}" '
             'data-floor="{0.floor}" data-origin="{0.origin}">'.format(spec, escape(spec.state)),
             '  <title>{}</title>'.format(escape(spec.name.replace('-', ' ').capitalize())),
             '  <desc>{}</desc>'.format(escape(spec.what.strip()))]
    if spec.state == 'idle':
        lines.append('  <metadata>{}</metadata>'.format(escape(json.dumps({'states': table}), quote=False)))
    if row.get('moves'):
        lines.append(MOTION)
    lines.append('  <!-- Tokens: {0}, {0}-shade, {0}-light, shadow. Canvas {1.width}x{1.height}, floor line y={1.floor},'
                 ' origin x={1.origin}. Draw upward from the floor line; every state file ({1.name}--<state>.svg) '
                 'keeps this canvas. -->'.format(material.name, spec))
    lines += _body(spec, material, tokens['shadow'], bool(row.get('moves')))
    if row.get('sign'):
        lines += signs.draw(row['sign'], spec.width - 20, 4, tokens)
    lines.append('</svg>')
    return '\n'.join(lines) + '\n'


def _check(spec: ObjectSpec, tokens: Mapping[str, str]) -> None:
    validate_name(spec.name)
    if not spec.what.strip():
        raise Refused('say in one sentence what the object shows (--what)')
    if not (MIN_SIDE <= spec.width <= MAX_SIDE and MIN_SIDE <= spec.height <= MAX_SIDE):
        raise Refused('the canvas is {}x{}; each side must be {} to {} px'.format(spec.width, spec.height, MIN_SIDE,
                                                                                  MAX_SIDE))
    if not (spec.height // 2 <= spec.floor <= spec.height and 0 <= spec.origin <= spec.width):
        raise Refused('the floor line (y={}) must lie in the lower half of the canvas and the origin (x={}) on it'
                      .format(spec.floor, spec.origin))
    if 'shadow' not in tokens:
        raise Refused('the tokens need a translucent "shadow" colour for the contact shadow')


def _body(spec: ObjectSpec, material: Material, shadow: str, moves: bool) -> List[str]:
    width = max(8, round(spec.width * 0.6))
    height = max(8, round((spec.floor - 24) * 0.7))
    left, top = spec.origin - width // 2, spec.floor - height
    outer = expected_radius(min(width, height))
    inner = expected_radius(min(width, height - LIP))
    opening = '  <g class="motion">' if moves else '  <g>'
    return [
        '  <g class="shadow"><ellipse cx="{}" cy="{}" rx="{}" ry="3" fill="{}"/></g>'.format(
            spec.origin, spec.floor, round(width * 0.55), shadow),
        opening,
        '    <g class="body">',
        '      <rect x="{}" y="{}" width="{}" height="{}" rx="{:g}" fill="{}"/>'.format(
            left, top, width, height, outer, material.shade),
        '      <rect x="{}" y="{}" width="{}" height="{}" rx="{:g}" fill="{}"/>'.format(
            left, top, width, height - LIP, inner, material.base),
        '      <rect x="{}" y="{}" width="{}" height="{}" rx="{:g}" fill="{}"/>'.format(
            left + 4, top + 3, width - 8, HIGHLIGHT, HIGHLIGHT / 2, material.light),
        '    </g>',
        '  </g>',
    ]


@dataclass(frozen=True)
class StateFile:
    text: str
    material: str  # the base file's material token, or '' when its Tokens note is gone


def render_state(base: str, state: str, row: Mapping[str, object], tokens: Mapping[str, str],
                 what: Optional[str] = None, material: Optional[str] = None) -> StateFile:
    """The state file drawn from its base file's text: the same root, title, desc and drawing (shadow, body and the
    rest), plus the state's sign and, for a moving state, the eased motion around the drawing but not its shadow.
    A `what` or `material` that differs from the base file is refused: a state file never restates them."""
    root = svg.parse(base)
    desc = svg.text_of(root, 'desc').strip()
    note = TOKENS_NOTE.search(base)
    known = note.group(1) if note else ''
    if what is not None and what.strip() != desc:
        raise Refused('--what differs from the <desc> of the base file ({!r}); a state file keeps it: drop --what, '
                      'or change the base file'.format(desc))
    if material is not None and material != known:
        raise Refused('--material {!r} differs from the material of the base file ({}); a state file keeps its '
                      'drawing: drop --material'.format(material, known or 'not recorded'))
    attributes = dict(root.attrs, **{'data-state': state})
    lines = ['<svg{}>'.format(_attributes(attributes))]
    lines += [line for child in root.children if child.tag in ('title', 'desc') for line in _write(child, 1)]
    drawing = [child for child in root.children if child.tag not in ('title', 'desc', 'metadata')
               and config.SIGN not in svg.classes(child)]
    still = [child for child in drawing if child.tag in ('style', 'defs') or config.SHADOW in svg.classes(child)]
    if row.get('moves'):
        lines.append(MOTION)
    lines.append('  <!-- Drawn from {}.svg: change only what the {} state changes. -->'.format(
        escape(root.attrs.get('data-object', ''), quote=False), escape(state, quote=False)))
    lines += [line for child in still for line in _write(child, 1)]
    moving = [child for child in drawing if child not in still]
    if row.get('moves'):
        lines += ['  <g class="motion">'] + [line for child in moving for line in _write(child, 2)] + ['  </g>']
    else:
        lines += [line for child in moving for line in _write(child, 1)]
    if row.get('sign'):
        lines += signs.draw(str(row['sign']), int(svg.number(root.attrs.get('width'))) - 20, 4, tokens)
    return StateFile('\n'.join(lines + ['</svg>']) + '\n', known)


def _attributes(attributes: Mapping[str, str]) -> str:
    return ''.join(' {}="{}"'.format(name, escape(value)) for name, value in attributes.items())


def _write(element: svg.Element, depth: int) -> List[str]:
    """element as indented SVG lines; a leaf keeps its trimmed text (comments and blank text are not kept)."""
    pad, opening = '  ' * depth, '<{}{}'.format(element.tag, _attributes(element.attrs))
    if element.children:
        inner = [line for child in element.children for line in _write(child, depth + 1)]
        return [pad + opening + '>'] + inner + [pad + '</{}>'.format(element.tag)]
    text = element.text.strip()
    if text:
        return [pad + opening + '>' + escape(text, quote=False) + '</{}>'.format(element.tag)]
    return [pad + opening + '/>']
