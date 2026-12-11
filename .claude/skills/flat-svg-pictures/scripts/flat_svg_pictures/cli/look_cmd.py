"""look: measure source geometry, token contrast and timeline evidence."""
from __future__ import annotations

import os
from ..app import look
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('look', help='measure SVG contrast, coverage, margins, loop and blank poses')
    parser.add_argument('target', help='one SVG or a folder of SVGs')
    parser.add_argument('--tokens', required=True, help='CSS or JSON colour token file')
    parser.add_argument('--style', default='flat', help='style-pack slug (default flat)')
    parser.add_argument('--timeline', help='the timeline spec installed in the SVG')
    parser.add_argument('--json', action='store_true', help='print measures and evidence as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    report = look.run(os.path.abspath(args.target), os.path.abspath(args.tokens), args.style,
                      os.path.abspath(args.timeline) if args.timeline else None)
    if args.json:
        output.emit_json(report)
    else:
        for path, result in report['files'].items():
            for measure in result['measures']:
                output.emit('{}: {} {} = {} {}'.format(path, 'ok' if measure['ok'] else measure['level'],
                            measure['name'], measure['value'], measure['detail']))
            for problem in result['problems']:
                output.emit('{}: {}'.format(path, problem))
        output.emit('look: {}'.format('passed' if report['ok'] else 'failed'))
    return 0 if report['ok'] else 1
