"""new-object: scaffold one catalogue object file. Parses its options, calls one use case and prints the result."""
from __future__ import annotations

import os

from ..app import new_object
from . import output

# The starter palette that ships with the skill: <skill>/assets/tokens.css.
STARTER_TOKENS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))), 'assets', 'tokens.css')


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('new-object', help='write the starting file of one catalogue object (a base file '
                                                      'with its states table, or one state file)')
    parser.add_argument('name', help='the object, lowercase words joined by hyphens (cargo-box)')
    parser.add_argument('--dir', required=True, help='the catalogue folder')
    parser.add_argument('--what', help='one sentence: what the object shows (needed for the base file; a state '
                                        'file keeps the base file\'s desc and refuses a different one)')
    parser.add_argument('--state', default='idle', help='idle writes <name>.svg; any other state of its table '
                                                        'writes <name>--<state>.svg on the same canvas')
    parser.add_argument('--width', type=int, help='canvas width in px at 1x (default 96)')
    parser.add_argument('--height', type=int, help='canvas height in px at 1x (default 96)')
    parser.add_argument('--floor', type=int, help='y of the floor line (default height - 8)')
    parser.add_argument('--origin', type=int, help='x of the anchor on the floor line (default width / 2)')
    parser.add_argument('--material', help='material token with -shade and -light tones (default: the first); a '
                                           'state file keeps the base file\'s and refuses a different one')
    parser.add_argument('--tokens', default=STARTER_TOKENS, help='token file, CSS or JSON (default: the starter '
                                                                 'palette in the skill)')
    parser.add_argument('--json', action='store_true', help='print the result as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    size = (args.width or 96, args.height or 96) if args.width or args.height else None
    result = new_object.run(args.name, os.path.abspath(args.dir), args.what, args.state, size, args.floor,
                            args.origin, args.material, os.path.abspath(args.tokens))
    if args.json:
        output.emit_json({'ok': True, 'result': result})
    else:
        output.emit('wrote {} (state {}, material {}, canvas {}x{}, floor y={}, origin x={})'.format(
            result.path, result.state, result.material or 'of the base file', *result.canvas))
    return 0
