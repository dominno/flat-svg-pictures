"""doctor: check Python and the programs the skill needs. Read-only."""
from __future__ import annotations

from ..app import doctor
from ..core import health
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('doctor', help='check Python and the programs this skill needs (read-only)')
    parser.add_argument('--json', action='store_true', help='print the checks as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    checks = doctor.run_doctor()
    ok = health.healthy(checks)
    if args.json:
        rows = [{'status': check.status, 'name': check.name, 'detail': check.detail} for check in checks]
        output.emit_json({'ok': ok, 'checks': rows})
    else:
        for check in checks:
            output.emit('{:<4} {}: {}'.format(check.status, check.name, check.detail))
    return 0 if ok else 1
