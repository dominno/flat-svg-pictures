"""scale-check: one scale per class in a view, from data-class and data-s marks. Read-only."""
from __future__ import annotations

import os

from ..app import scale_check
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('scale-check', help='check that a view draws each class of object at one scale '
                                                       '(read-only)')
    parser.add_argument('svg', help='the view: placed objects carry data-class and data-s')
    parser.add_argument('--json', action='store_true', help='print the classes and findings as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    report = scale_check.run(os.path.abspath(args.svg))
    ok = not report.findings
    if args.json:
        output.emit_json({'ok': ok, 'classes': report.classes, 'findings': report.findings})
    else:
        for finding in report.findings:
            output.emit(str(finding))
        for name, scales in sorted(report.classes.items()):
            output.emit('{}: {} object(s) at scale {}'.format(name, len(scales), ', '.join(
                '{:g}'.format(value) for value in sorted(set(scales)))))
        output.emit('scale-check: {}'.format('one scale per class' if ok else 'failed'))
    return 0 if ok else 1
