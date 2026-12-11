"""paper: generate bounded paper marks from an explicit seed."""
from __future__ import annotations

import os

from ..app import paper
from ..core.paper import KINDS
from . import output
from .new_object_cmd import STARTER_TOKENS


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('paper', help='write seeded paper dots or stepped polygons')
    parser.add_argument('--seed', type=int, required=True, help='integer seed; same inputs give identical bytes')
    parser.add_argument('--w', type=int, required=True, help='canvas width in px (1 to 16384)')
    parser.add_argument('--h', type=int, required=True, help='canvas height in px (1 to 16384)')
    parser.add_argument('--kind', choices=KINDS, required=True)
    parser.add_argument('--out', required=True, help='new SVG file to write')
    parser.add_argument('--tokens', default=STARTER_TOKENS, help='CSS or JSON tokens containing paper-tone')
    parser.add_argument('--json', action='store_true', help='print the result as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    written = paper.run(args.seed, args.w, args.h, args.kind, os.path.abspath(args.out), os.path.abspath(args.tokens))
    if args.json:
        output.emit_json({'ok': True, 'written': written, 'seed': args.seed, 'kind': args.kind})
    else:
        output.emit('wrote {} (paper {}, seed {})'.format(written, args.kind, args.seed))
    return 0
