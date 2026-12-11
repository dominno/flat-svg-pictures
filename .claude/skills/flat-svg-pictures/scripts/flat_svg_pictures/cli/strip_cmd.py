"""strip: lay captured PNG frames on a reusable sheet page."""
from __future__ import annotations

import os
from ..app import strip
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('strip', help='write an HTML contact strip of PNG frames in argument order')
    parser.add_argument('frames', nargs='+', help='PNG files, in time order')
    parser.add_argument('--out', required=True, help='the HTML sheet to write')
    parser.add_argument('--title', default='Frames', help='the sheet title')
    parser.add_argument('--json', action='store_true', help='print the result as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    out = os.path.abspath(args.out)
    paths = [os.path.abspath(path) for path in args.frames]
    sources = [os.path.relpath(path, os.path.dirname(out)).replace(os.sep, '/') for path in paths]
    result = strip.run(paths, sources, out, args.title)
    if args.json:
        output.emit_json({'ok': True, 'result': result})
    else:
        output.emit('wrote {} ({} frames)'.format(result.out, result.pictures))
    return 0
