"""sheet: write an HTML contact sheet of every SVG under a folder, at 1x and 2x."""
from __future__ import annotations

import os

from ..app import sheet
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('sheet', help='write an HTML contact sheet of every .svg under a folder (1x on '
                                                 'a floor tint, 2x on white)')
    parser.add_argument('folder', help='the folder of pictures')
    parser.add_argument('--out', help='the HTML file (default: <folder>/index.html)')
    parser.add_argument('--title', help='the page title (default: the folder name)')
    parser.add_argument('--json', action='store_true', help='print the result as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    folder = os.path.abspath(args.folder)
    out = os.path.abspath(args.out) if args.out else os.path.join(folder, 'index.html')
    prefix = os.path.relpath(folder, os.path.dirname(out)).replace(os.sep, '/')
    result = sheet.run(folder, out, '' if prefix == '.' else prefix, args.title or os.path.basename(folder))
    if args.json:
        output.emit_json({'ok': True, 'result': result})
    else:
        output.emit('wrote {} ({} pictures)'.format(result.out, result.pictures))
    return 0
