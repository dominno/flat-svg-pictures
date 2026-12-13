"""palette: list material, tone and sign colour pairs of a token file that sit too close (CIE76 Delta E)."""
from __future__ import annotations

import os

from ..app import palette
from ..core import config
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('palette', help='list material bases, touching tones and sign colours of a token '
                                                   'file that are too close (CIE76 Delta E)')
    parser.add_argument('tokens', help='CSS or JSON colour token file')
    parser.add_argument('--min', type=float, default=config.PALETTE_MIN,
                        help='least Delta E between two material bases (default {:g})'.format(config.PALETTE_MIN))
    parser.add_argument('--json', action='store_true', help='print the report as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    report = palette.run(os.path.abspath(args.tokens), args.min)
    if args.json:
        output.emit_json(dict(output.plain(report), ok=report.ok))
    else:
        for pair in report.pairs:
            output.emit('{} {} {} = {} (min {:g}; {} {})'.format(pair.kind, pair.first, pair.second, pair.delta_e,
                                                                pair.minimum, pair.first_value, pair.second_value))
        output.emit('palette: {}'.format('passed' if report.ok else 'failed'))
    return 0 if report.ok else 1
