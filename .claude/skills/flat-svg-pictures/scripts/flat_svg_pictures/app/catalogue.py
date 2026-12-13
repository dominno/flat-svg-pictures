"""Use cases: catalogue list and catalogue add. Read the starter catalogue shipped in the skill (assets/catalogue)
through the files port and copy objects into a project's catalogue, recoloured to its tokens when asked."""
from __future__ import annotations

import posixpath
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

from ..core import catalogue
from ..core.errors import Refused
from ..port import files, tokens

# Resolve from the installed skill, independently of the caller's current directory.
ASSETS = posixpath.join(posixpath.dirname(posixpath.dirname(posixpath.dirname(posixpath.dirname(
    __file__.replace('\\', '/'))))), 'assets')
SHIPPED = posixpath.join(ASSETS, 'catalogue')
DEFAULT_TOKENS = posixpath.join(ASSETS, 'tokens.css')


@dataclass(frozen=True)
class Added:
    objects: List[str]
    paths: List[str]
    recoloured: bool


def list_objects(folder: str = SHIPPED) -> List[catalogue.Entry]:
    return catalogue.entries(_read(folder))


def add(names: Sequence[str], target: str, tokens_path: Optional[str] = None, force: bool = False,
        folder: str = SHIPPED, default_tokens: str = DEFAULT_TOKENS) -> Added:
    """Copy the named objects' base and state files into target. With tokens_path, recolour them by token name
    from default_tokens to that palette. Refused before anything is written: an unknown name, a colour that cannot
    be recoloured, or (without force) a file that already exists."""
    texts = _read(folder)
    by_name = {entry.name: entry for entry in catalogue.entries(texts)}
    chosen = catalogue.select(list(names), sorted(by_name))
    picked = {path: texts[path] for name in chosen for path in by_name[name].files}
    if tokens_path is not None:
        loader = tokens.use()
        picked = catalogue.recolour(picked, loader.load(default_tokens), loader.load(tokens_path))
    store = files.use()
    taken = [path for path in picked if store.exists(posixpath.join(target, path))]
    if taken and not force:
        raise Refused('{} already in {}: keep your copy, or add --force to replace it'.format(
            ', '.join(taken), target))
    written = []
    for path, text in picked.items():
        written.append(posixpath.join(target, path))
        store.write_text(written[-1], text)
    return Added(chosen, written, tokens_path is not None)


def _read(folder: str) -> Dict[str, str]:
    store = files.use()
    return {path: store.read_text(posixpath.join(folder, path)) for path in store.list_files(folder, ['*.svg'])}
