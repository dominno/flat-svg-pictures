"""Start or check a review bundle. The CLI has no approve switch."""

from argparse import ArgumentParser, Namespace
from pathlib import Path

from ..app import frame_reviews
from ..core.frame_review import APPROVED
from . import output


def add_parser(subparsers) -> None:
    parser: ArgumentParser = subparsers.add_parser('review', help='record a draft or check an exact frame verdict')
    parser.add_argument('folder', help='folder with frame.svg, preview.png and thumbnail.png')
    parser.add_argument('--draft', action='store_true', help='write a new draft only, without approving')
    parser.add_argument('--json', action='store_true', help='print JSON')
    parser.set_defaults(handler=run)


def run(args: Namespace) -> int:
    result = frame_reviews.run(Path(args.folder).absolute().as_posix(), args.draft)
    approved = result.status == APPROVED
    ok = args.draft or approved
    if args.json:
        output.emit_json({'ok': ok, 'approved': approved, 'status': result.status, 'changed': result.changed})
    else:
        suffix = ': ' + ', '.join(result.changed) if result.changed else ''
        output.emit('frame review: {}{}'.format(result.status, suffix))
    return 0 if ok else 1
