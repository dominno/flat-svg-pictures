"""Adapter for the files port: the local file system."""
from __future__ import annotations

import fnmatch
import os
from typing import List, Sequence

from ..port.files import FilesUnavailable


class FilesAdapter:
    def read_text(self, path: str) -> str:
        return self.read_bytes(path).decode('utf-8', errors='replace')

    def read_bytes(self, path: str) -> bytes:
        try:
            with open(path, 'rb') as handle:
                return handle.read()
        except OSError as problem:
            raise FilesUnavailable('cannot read {}: {}'.format(path, problem.strerror or problem))

    def write_text(self, path: str, text: str) -> None:
        try:
            folder = os.path.dirname(os.path.abspath(path))
            os.makedirs(folder, exist_ok=True)
            with open(path, 'w', encoding='utf-8', newline='\n') as handle:
                handle.write(text)
        except OSError as problem:
            raise FilesUnavailable('cannot write {}: {}'.format(path, problem.strerror or problem))

    def list_files(self, folder: str, patterns: Sequence[str]) -> List[str]:
        if not os.path.isdir(folder):
            raise FilesUnavailable('{} is not a folder'.format(folder))
        found = []
        for current, folders, names in os.walk(folder):
            folders[:] = sorted(name for name in folders if not name.startswith('.'))
            for name in names:
                if any(fnmatch.fnmatch(name, pattern) for pattern in patterns):
                    found.append(os.path.relpath(os.path.join(current, name), folder).replace(os.sep, '/'))
        return sorted(found)

    def is_folder(self, path: str) -> bool:
        return os.path.isdir(path)

    def exists(self, path: str) -> bool:
        return os.path.exists(path)
