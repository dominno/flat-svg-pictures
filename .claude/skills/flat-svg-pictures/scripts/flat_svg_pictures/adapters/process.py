"""The one process seam: every program an adapter starts goes through run().

No other module imports subprocess, uses shell=True or calls os.system, os.exec*, os.spawn* or os.fork;
tests/test_architecture.py checks that, and that only adapters import this module. run() takes an argv list and
refuses, however the list was built, one that hands text to a shell (sh -c, bash -lc, env sh -c, cmd /c,
powershell -Command, or a shell with no script to run), so no shell ever re-parses an argument.
"""
from __future__ import annotations

import os
import subprocess as _subprocess
from typing import Any, Dict, Mapping, Optional, Sequence, Union

CompletedProcess = _subprocess.CompletedProcess
TimeoutExpired = _subprocess.TimeoutExpired
SHELLS = frozenset({'sh', 'bash', 'zsh', 'dash', 'ksh', 'mksh', 'ash', 'fish', 'csh', 'tcsh', 'cmd', 'powershell',
                    'pwsh'})


def run(argv: Sequence[str], *, cwd: Optional[str] = None, timeout: float = 60,
        env: Optional[Mapping[str, str]] = None, stdin: Union[str, bytes, None] = None,
        binary: bool = False) -> CompletedProcess:
    """Run argv to completion and capture its output: text (UTF-8, undecodable bytes replaced) or, with binary,
    bytes. A missing program raises FileNotFoundError."""
    if isinstance(argv, (str, bytes)):
        raise TypeError('run() takes an argv list, not shell text')
    words = list(argv)
    if shell_text(words):
        raise ValueError('run() does not hand text to a shell ({}): run the program itself, one argument per '
                         'word'.format(' '.join(os.fsdecode(word) for word in words[:3])))
    text: Dict[str, Any] = {} if binary else {'encoding': 'utf-8', 'errors': 'replace'}
    return _subprocess.run(words, cwd=cwd, env=None if env is None else dict(env), input=stdin,
                           capture_output=True, timeout=timeout, check=False, **text)


def shell_text(argv: Sequence[str]) -> bool:
    """Whether argv runs a shell (also through env or busybox) with a command option (-c, -lc, /c, -Command) or
    with no script, so that it would read commands from its input."""
    words = [os.fsdecode(word) for word in argv]
    while words and _program(words[0]) in ('env', 'busybox'):
        words = words[1:]
        while words and (words[0].startswith('-') or '=' in words[0]):
            words = words[1:]
    if not words or _program(words[0]) not in SHELLS:
        return False
    for word in words[1:]:
        if word.lower() in ('/c', '/k', '-command', '--command') or (
                word[:1] == '-' and word[1:].isalpha() and 'c' in word):
            return True
        if word[:1] not in ('-', '+') and not (len(word) == 2 and word[0] == '/'):
            return False  # the script the shell runs; its arguments are not parsed again
    return True


def _program(word: str) -> str:
    name = word.replace('\\', '/').rsplit('/', 1)[-1].lower()
    return name[:-len('.exe')] if name.endswith('.exe') else name
