"""capture: a PNG of an SVG or HTML file at a moment of its animation (optional: Playwright with Chromium)."""
from __future__ import annotations

import os

from ..app import capture
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('capture', help='screenshot a picture at a moment of its animation (needs '
                                                   'Playwright and Chromium; says "not run" without them)')
    parser.add_argument('source', help='an .svg or .html file')
    parser.add_argument('--out', required=True, help='the .png to write')
    parser.add_argument('--width', type=int, help='viewport width in px (default: the SVG width)')
    parser.add_argument('--height', type=int, help='viewport height in px (default: the SVG height)')
    parser.add_argument('--scale', type=float, default=1.0, help='device pixels per px: 2 for a 2x picture')
    times = parser.add_mutually_exclusive_group()
    times.add_argument('--range', help='inclusive start:end:step seconds; writes <out stem>-0000.png etc.')
    times.add_argument('--at', type=float, default=0.0, help='seconds into the animations (default 0, the still '
                                                              'pose)')
    parser.add_argument('--reduced-motion', action='store_true', help='emulate prefers-reduced-motion: reduce')
    parser.add_argument('--json', action='store_true', help='print the result as JSON')
    parser.set_defaults(handler=run)


def run(args) -> int:
    size = (args.width, args.height) if args.width and args.height else None
    if args.range is not None:
        return _range(args, size)
    result = capture.run(os.path.abspath(args.source), os.path.abspath(args.out), size, args.scale, args.at,
                         args.reduced_motion)
    if args.json:
        output.emit_json({'ok': True, 'result': result})
    else:
        output.emit('wrote {} ({}x{} px at {:g}x, t={:g} s, {} bytes)'.format(
            result.out, result.width, result.height, result.scale, result.at, result.bytes))
    return 0


def _range(args, size) -> int:
    results = capture.run_range(os.path.abspath(args.source), os.path.abspath(args.out), size, args.scale,
                                args.range, args.reduced_motion)
    if args.json:
        output.emit_json({'ok': True, 'frames': results})
    else:
        for frame in results:
            output.emit('wrote {} (t={:g} s, {} bytes)'.format(frame.out, frame.at, frame.bytes))
    return 0
