"""Adapter for the system port: the running interpreter, the operating system and PATH."""
from __future__ import annotations

import os
import platform as _platform
import re
import shutil
import sys
from typing import Optional, Tuple

from . import process

VERSION = re.compile(r'(\d+)\.(\d+)(?:\.(\d+))?')


class LocalSystem:
    def python_version(self) -> Tuple[int, int, int]:
        major, minor, micro = sys.version_info[:3]
        return major, minor, micro

    def platform(self) -> str:
        return _platform.platform(terse=True)

    def find_tool(self, name: str) -> Optional[str]:
        return shutil.which(name)

    def tool_version(self, name: str) -> Optional[Tuple[int, ...]]:
        """Runs `<name> --version`, but never a program in the current folder (Windows finds those before PATH)."""
        path = shutil.which(name)
        here = os.path.normcase(os.path.abspath(os.getcwd()))
        if path is None or os.path.normcase(os.path.dirname(os.path.abspath(path))) == here:
            return None
        try:
            result = process.run([path, '--version'], timeout=30)
        except (OSError, process.TimeoutExpired):
            return None
        found = VERSION.search(result.stdout or '')
        return tuple(int(part) for part in found.groups() if part) if found else None
