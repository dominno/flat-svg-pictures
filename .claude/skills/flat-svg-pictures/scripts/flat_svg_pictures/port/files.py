"""Port: files. Reading and writing the pictures, specs and manifests; the adapter is adapters/files.py."""
from __future__ import annotations

from typing import List, Protocol, Sequence

from ..core.errors import Failed
from .binding import Slot


class FilesUnavailable(Failed):
    """A file or folder could not be read or written; the command line reports it with exit code 1."""


class Files(Protocol):
    def read_text(self, path: str) -> str:
        """The UTF-8 text of the file at path; FilesUnavailable when it cannot be read."""

    def read_bytes(self, path: str) -> bytes:
        """The bytes of the file at path; FilesUnavailable when it cannot be read."""

    def write_text(self, path: str, text: str) -> None:
        """Write text as UTF-8 with \\n line ends, creating missing parent folders."""

    def list_files(self, folder: str, patterns: Sequence[str]) -> List[str]:
        """Paths under folder (recursive, relative, with /) whose file name matches a glob pattern, sorted."""

    def is_folder(self, path: str) -> bool:
        """Whether path is an existing folder."""

    def exists(self, path: str) -> bool:
        """Whether a file or folder exists at path."""


use: Slot[Files] = Slot('files')
