"""catalogue: list the starter objects shipped with the skill, or copy some into a project's catalogue."""
from __future__ import annotations

import os

from ..app import catalogue
from . import output


def add_parser(subparsers) -> None:
    parser = subparsers.add_parser('catalogue', help='list the starter catalogue shipped with the skill, or copy '
                                                     'objects from it into a project catalogue')
    actions = parser.add_subparsers(dest='action', metavar='<action>')
    actions.required = True
    listing = actions.add_parser('list', help='each shipped object with its title, desc, canvas and states')
    listing.add_argument('--json', action='store_true', help='print the objects as JSON')
    listing.set_defaults(handler=run_list)
    adding = actions.add_parser('add', help='copy objects (base and state files) into a project catalogue, '
                                            'recoloured by token name with --tokens')
    adding.add_argument('names', nargs='+', metavar='name', help='a shipped object (see catalogue list)')
    adding.add_argument('--dir', required=True, help='the project catalogue folder; created when missing')
    adding.add_argument('--tokens', help='the project token file (CSS or JSON): each colour becomes the value of the '
                                         'same token name there (default: copy unchanged, in the starter palette)')
    adding.add_argument('--force', action='store_true', help='replace files that already exist')
    adding.add_argument('--json', action='store_true', help='print the result as JSON')
    adding.set_defaults(handler=run_add)


def run_list(args) -> int:
    entries = catalogue.list_objects()
    if args.json:
        output.emit_json({'ok': True, 'objects': entries})
        return 0
    for entry in entries:
        output.emit('{} "{}" {}x{} floor {} origin {} [{}]: {}'.format(entry.name, entry.title, *entry.canvas,
                                                                        ', '.join(entry.states), entry.desc))
    return 0


def run_add(args) -> int:
    result = catalogue.add(args.names, os.path.abspath(args.dir),
                           os.path.abspath(args.tokens) if args.tokens else None, args.force)
    if args.json:
        output.emit_json({'ok': True, 'result': result})
    else:
        output.emit('wrote {} file(s) of {} into {}{}'.format(len(result.paths), ', '.join(result.objects),
                                                               os.path.abspath(args.dir),
                                                               ' (recoloured)' if result.recoloured else ''))
    return 0
