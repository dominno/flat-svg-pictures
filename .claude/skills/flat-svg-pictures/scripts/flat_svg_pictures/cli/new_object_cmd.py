"""new-object: new object. Parses its options, calls one use case and prints the result."""
from __future__ import annotations

from ..app import new_object
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('new-object', help='new object')  # scaffold: describe the command
    parser.add_argument('target', help='what the command works on')  # scaffold: the real arguments
    parser.add_argument('--json', action='store_true', help='print the result as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    result = new_object.run(args.target)
    if args.json:
        output.emit_json({'ok': True, 'result': result})
    else:
        output.emit(output.text(result))
    return 0
