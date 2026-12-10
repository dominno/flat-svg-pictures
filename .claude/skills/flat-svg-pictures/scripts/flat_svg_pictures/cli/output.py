"""Everything the helper prints goes through here: results to stdout, problems to stderr. Characters the console
cannot show are escaped instead of crashing the command; results become plain JSON data or readable text."""
from __future__ import annotations

import dataclasses
import json
import sys


def emit(text: str = '') -> None:
    _write(sys.stdout, text)


def emit_json(data) -> None:
    _write(sys.stdout, json.dumps(plain(data), indent=2, sort_keys=True))


def fail(message: str) -> None:
    _write(sys.stderr, message)


def plain(value):
    """A use case's result as JSON data: dataclasses become objects, tuples and sets lists."""
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return plain(dataclasses.asdict(value))
    if isinstance(value, dict):
        return {str(key): plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [plain(item) for item in value]
    return value if value is None or isinstance(value, (str, int, float, bool)) else str(value)


def text(value) -> str:
    """A use case's result for people: plain strings as they are, anything else as indented JSON."""
    return value if isinstance(value, str) else json.dumps(plain(value), indent=2, sort_keys=True)


def _write(stream, message: str) -> None:
    encoding = getattr(stream, 'encoding', None) or 'utf-8'
    print(message.encode(encoding, 'backslashreplace').decode(encoding), file=stream)
