"""The argument parser: one subcommand per module listed in registry.py. With --json, even a usage error prints
JSON, so an agent always gets the same shape."""
from __future__ import annotations

import argparse
import sys

from .. import __version__
from ..core import config
from . import output
from .registry import COMMANDS


class Parser(argparse.ArgumentParser):
    def error(self, message):
        if '--json' in sys.argv[1:]:
            output.emit_json({'ok': False, 'error': 'usage', 'message': message})
            raise SystemExit(2)
        super().error(message)


def build_parser() -> argparse.ArgumentParser:
    parser = Parser(prog=config.COMMAND, description='The {} skill helper.'.format(config.NAME))
    parser.add_argument('--version', action='version', version='{} {}'.format(config.COMMAND, __version__))
    subparsers = parser.add_subparsers(dest='command', metavar='<command>', parser_class=Parser)
    subparsers.required = True
    for command in COMMANDS:
        command.add_parser(subparsers)
    return parser
