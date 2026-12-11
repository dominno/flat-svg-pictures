"""stroke: render seeded ink polylines and curves to a pasteable SVG fragment."""
from __future__ import annotations

import os

from ..app import stroke
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('stroke', help='render a seeded ink stroke spec as an SVG fragment')
    parser.add_argument('spec', help='JSON spec with seed, weight and strokes')
    parser.add_argument('--out', required=True, help='SVG fragment to write')
    parser.add_argument('--style', help='ink pack slug (otherwise the spec style field)')
    parser.add_argument('--json', action='store_true', help='print the result as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    result = stroke.run(os.path.abspath(args.spec), os.path.abspath(args.out), args.style)
    if args.json:
        output.emit_json({'ok': True, 'result': result})
    else:
        output.emit('stroke {}: wrote {}'.format(result.style, result.written))
    return 0
