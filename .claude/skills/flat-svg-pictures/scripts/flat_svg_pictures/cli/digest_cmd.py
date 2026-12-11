"""digest: record (--write) or check the sha256 manifest of a folder of generated pictures and their inputs."""
from __future__ import annotations

import os

from ..app import digest
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('digest', help='record or check a sha256 manifest of the .svg, .html, .css and .png '
                                                  'files in a folder: CURRENT, STALE, CHANGED or MISSING')
    parser.add_argument('folder', help='the folder of generated files')
    parser.add_argument('--input', action='append', default=[], help='a file the outputs are made from (tokens, '
                                                                     'a timeline spec); repeat; with --write')
    parser.add_argument('--write', action='store_true', help='record the manifest now (otherwise only check it)')
    parser.add_argument('--manifest', default='digest.json', help='the manifest file name in the folder')
    parser.add_argument('--tokens', help='with --write, measure look using these colour tokens')
    parser.add_argument('--style', default='flat', help='pack for measured look (default flat)')
    parser.add_argument('--timeline', help='timeline spec for measured look')
    parser.add_argument('--json', action='store_true', help='print the report as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    folder = os.path.abspath(args.folder)
    inputs = [os.path.relpath(os.path.abspath(path), folder).replace(os.sep, '/') for path in args.input]
    report = digest.run(folder, inputs, args.write, args.manifest,
                        os.path.abspath(args.tokens) if args.tokens else None, args.style,
                        os.path.abspath(args.timeline) if args.timeline else None)
    ok = report.status == 'CURRENT' and (report.look is None or report.look['ok'])
    if args.json:
        output.emit_json(dict(output.plain(report), ok=ok))
    elif args.write:
        output.emit('digest: recorded {}'.format(os.path.join(folder, args.manifest)))
    else:
        for label, paths in (('input changed', report.stale_inputs), ('output changed', report.changed),
                             ('missing', report.missing), ('not recorded', report.unlisted)):
            for path in paths:
                output.emit('{}: {}'.format(label, path))
        output.emit('digest: {}'.format(report.status))
    if not args.json and report.look is not None:
        output.emit('look (recorded): {}'.format('passed' if report.look['ok'] else 'failed (measures in manifest)'))
    return 0 if ok else 1
