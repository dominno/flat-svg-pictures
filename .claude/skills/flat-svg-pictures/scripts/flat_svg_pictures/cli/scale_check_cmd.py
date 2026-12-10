"""scale-check: scale check. Parses its options, calls one use case and prints the result."""
from __future__ import annotations

from ..app import scale_check
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('scale-check', help='scale check')  # scaffold: describe the command
    parser.add_argument('target', help='what the command works on')  # scaffold: the real arguments
    parser.add_argument('--json', action='store_true', help='print the result as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    result = scale_check.run(args.target)
    if args.json:
        output.emit_json({'ok': True, 'result': result})
    else:
        output.emit(output.text(result))
    return 0
