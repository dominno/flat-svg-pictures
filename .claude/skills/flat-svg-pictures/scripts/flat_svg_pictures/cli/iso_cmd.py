"""iso: generate a deterministic fragment from a JSON scene."""
from __future__ import annotations

import os

from ..app import iso
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('iso', help='build isometric polygons from a JSON scene')
    parser.add_argument('scene', help='JSON scene with an objects list')
    parser.add_argument('--out', required=True, help='SVG fragment to write')
    parser.add_argument('--tokens', default=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.dirname(__file__)))), 'assets', 'tokens.css'), help='CSS or JSON colour tokens')
    parser.add_argument('--json', action='store_true', help='report the written path as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    written = iso.run(os.path.abspath(args.scene), os.path.abspath(args.out), os.path.abspath(args.tokens))
    if args.json:
        output.emit_json({'ok': True, 'written': written})
    else:
        output.emit('iso: wrote ' + written)
    return 0
