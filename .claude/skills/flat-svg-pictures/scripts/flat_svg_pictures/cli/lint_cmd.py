"""lint: judge SVG pictures against the style, motion and object rules. Read-only."""
from __future__ import annotations

import os
from argparse import Namespace
from pathlib import Path

from ..app import lint
from ..core.style_card import is_style_id
from . import output
from .assets import ASSETS


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('lint', help='check SVG pictures against the style, motion and object rules '
                                                '(read-only)')
    parser.add_argument('target', help='a folder (every .svg under it) or one .svg file')
    style = parser.add_mutually_exclusive_group(required=True)
    style.add_argument('--tokens', help='the token file to use with the original diagram rules (CSS or JSON)')
    style.add_argument('--style', help='a built-in style id or a local path to a style.json card')
    parser.add_argument('--strict', action='store_true', help='warnings fail too')
    parser.add_argument('--json', action='store_true', help='print the findings as JSON')
    parser.set_defaults(handler=run)


def _read_report(args: Namespace) -> lint.LintReport:
    target = os.path.abspath(args.target)
    if not args.style:
        return lint.run(target, os.path.abspath(args.tokens))
    card = (ASSETS / 'styles' / args.style / 'style.json' if is_style_id(args.style)
            else Path(args.style).absolute())
    return lint.run_with_style(target, card.as_posix())


def run(args) -> int:
    report = _read_report(args)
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
