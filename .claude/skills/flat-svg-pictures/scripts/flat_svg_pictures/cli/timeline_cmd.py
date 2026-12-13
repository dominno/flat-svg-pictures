"""timeline: turn a story timeline spec into CSS keyframes. Prints it, or writes --out, or splices it --into an SVG."""
from __future__ import annotations

import os

from ..app import timeline
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('timeline', help='turn a timeline spec (JSON) into travel, reactions and '
                                                    'ordered drawing reveals')
    parser.add_argument('spec', help='the timeline spec, a JSON file')
    where = parser.add_mutually_exclusive_group()
    where.add_argument('--into', help='an SVG whose <style> holds the /* timeline:<name> begin */ and end markers')
    where.add_argument('--out', help='a .css file to write')
    parser.add_argument('--json', action='store_true', help='print the arrival times (and the CSS) as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    absolute = (lambda path: os.path.abspath(path) if path else None)
    result = timeline.run(os.path.abspath(args.spec), absolute(args.out), absolute(args.into))
    if args.json:
        output.emit_json({'ok': True, 'result': result})
        return 0
    if not result.written:
        output.emit(result.css)
    for arrival in result.arrivals:
        output.emit('{}: arrives {:.2f} s ({:g}%), leaves {:.2f} s'.format(arrival.id, arrival.arrive,
                                                                          arrival.arrive_pct, arrival.leave))
    output.emit('timeline {}: {:g} s {}, {} travel stops{}'.format(
        result.name, result.duration,
        'once' if not result.loop else 'loop' if 'infinite' in result.css else 'drawing', result.stops,
        ', wrote ' + result.written if result.written else ''))
    return 0
