"""lint: judge SVG pictures against the style, motion and object rules. Read-only."""
from __future__ import annotations

import os

from ..app import lint, stylepacks
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('lint', help='check SVG pictures against the style, motion and object rules '
                                                '(read-only)')
    parser.add_argument('target', nargs='?', help='a folder (every .svg under it) or one .svg file')
    parser.add_argument('--tokens', help='the token file the colours must come from (CSS or JSON)')
    parser.add_argument('--style', default='flat', help='style-pack slug (default: flat)')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--list-styles', action='store_true', help='list the installed style packs')
    modes.add_argument('--explain', metavar='RULE', help='show the selected pack\'s pitfalls for a rule')
    parser.add_argument('--strict', action='store_true', help='warnings fail too')
    parser.add_argument('--json', action='store_true', help='print the findings as JSON')
    parser.set_defaults(handler=run, lint_parser=parser)


def run(args) -> int:
    if args.list_styles or args.explain is not None:
        return _information(args)
    if not args.target or not args.tokens:
        args.lint_parser.error('lint requires target and --tokens unless using --list-styles or --explain')
    report = lint.run(os.path.abspath(args.target), os.path.abspath(args.tokens), args.style)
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


def _information(args) -> int:
    if args.list_styles:
        packs = stylepacks.list_styles()
        rows = [dict(slug=pack.slug, title=pack.title, family=pack.family, summary=pack.summary) for pack in packs]
        if args.json:
            output.emit_json({'ok': True, 'styles': rows})
        else:
            for pack in packs:
                output.emit('{} ({}) — {}: {}'.format(pack.slug, pack.family, pack.title, pack.summary))
    else:
        pitfalls = stylepacks.explain(args.explain, args.style)
        moves = stylepacks.camera_moves(args.style) if args.explain == 'camera' else None
        if args.json:
            result = {'ok': True, 'style': args.style, 'rule': args.explain, 'pitfalls': pitfalls}
            if moves is not None:
                result['camera'] = dict(moves)
            output.emit_json(result)
        else:
            output.emit('{} [{}]'.format(args.style, args.explain))
            for pitfall in pitfalls:
                output.emit('Symptom: {}\nCause: {}\nFix: {}'.format(pitfall.symptom, pitfall.cause, pitfall.fix))
            if not pitfalls:
                output.emit('No pitfall text for this rule in the selected pack.')
            if moves is not None:
                for move, expression in moves.items():
                    output.emit('{}: {}'.format(move, expression))
                if not moves:
                    output.emit('No camera moves are allowed by this pack.')
    return 0
