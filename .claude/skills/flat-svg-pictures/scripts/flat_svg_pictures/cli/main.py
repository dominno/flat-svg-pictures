"""main(): parse the command line and run the chosen command's handler."""
from __future__ import annotations

from typing import List, Optional

from ..core.errors import HelperError
from . import output
from .parser import build_parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.handler(args)
    except HelperError as problem:
        return _report(args, problem.label, str(problem), problem.exit_code)
    except OSError as problem:  # a file or program the command needed failed: a `failed:` line, not a traceback
        return _report(args, 'failed', str(problem), 1)
    except KeyboardInterrupt:
        output.fail('interrupted')
        return 130


def _report(args, label: str, message: str, exit_code: int) -> int:
    if getattr(args, 'json', False):
        output.emit_json({'ok': False, 'error': label, 'message': message})
    else:
        output.fail('{}: {}'.format(label, message))
    return exit_code
