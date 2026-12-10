"""lint: judge SVG pictures against the style, motion and object rules. Read-only."""
from __future__ import annotations

import os

from ..app import lint
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('lint', help='check SVG pictures against the style, motion and object rules '
                                                '(read-only)')
    parser.add_argument('target', help='a folder (every .svg under it) or one .svg file')
    parser.add_argument('--tokens', required=True, help='the token file the colours must come from (CSS or JSON)')
    parser.add_argument('--strict', action='store_true', help='warnings fail too')
    parser.add_argument('--json', action='store_true', help='print the findings as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    report = lint.run(os.path.abspath(args.target), os.path.abspath(args.tokens))
    ok = report.errors == 0 and not (args.strict and report.warnings)
    if args.json:
        output.emit_json({'ok': ok, 'files': report.files, 'errors': report.errors, 'warnings': report.warnings,
                          'findings': report.findings})
    else:
        for finding in report.findings:
            output.emit(str(finding))
        output.emit('lint: {} file(s), {} error(s), {} warning(s)'.format(report.files, report.errors,
                                                                          report.warnings))
    return 0 if ok else 1
