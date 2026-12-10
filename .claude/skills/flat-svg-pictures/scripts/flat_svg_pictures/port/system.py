"""Port: facts about the machine the helper runs on. The adapter is adapters/local_system.py."""
from __future__ import annotations

from typing import Optional, Protocol, Tuple

from .binding import Slot


class System(Protocol):
    def python_version(self) -> Tuple[int, int, int]:
        """The running Python's (major, minor, micro)."""

    def platform(self) -> str:
        """A short description of the operating system, for reports."""

    def find_tool(self, name: str) -> Optional[str]:
        """The path of program `name` on PATH, or None."""

    def tool_version(self, name: str) -> Optional[Tuple[int, ...]]:
        """The version program `name` reports with --version, like (2, 43, 0), or None when it cannot tell."""


use: Slot[System] = Slot('system')
