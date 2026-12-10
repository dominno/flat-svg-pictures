"""Adapter for the files port: the real files integration lives here and nowhere else."""
from __future__ import annotations

from ..port.files import FilesUnavailable


class FilesAdapter:
    def fetch(self, key: str) -> str:  # scaffold: implement the real operations of the port
        raise FilesUnavailable('FilesAdapter.fetch({!r}) is not implemented yet'.format(key))
