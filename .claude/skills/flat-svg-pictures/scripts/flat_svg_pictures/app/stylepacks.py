"""Load and validate style packs through the existing files port; no file access in core."""
from __future__ import annotations

import posixpath
from typing import List, Mapping

from ..core import health, stylepack
from ..core.errors import HelperError, Refused
from ..core.rule_registry import RULE_IDS
from ..port import files

# Resolve from the installed skill, independently of the caller's current directory.
STYLES = posixpath.join(posixpath.dirname(posixpath.dirname(posixpath.dirname(posixpath.dirname(
    __file__.replace('\\', '/'))))), 'styles')


def load(slug: str = 'flat', folder: str = STYLES) -> stylepack.StylePack:
    stylepack.validate_slug(slug)
    pack = stylepack.parse(files.use().read_text(posixpath.join(folder, slug, 'pack.json')))
    if pack.slug != slug:
        raise Refused('slug: pack {!r} is stored under {!r}'.format(pack.slug, slug))
    return pack


def list_styles(folder: str = STYLES) -> List[stylepack.StylePack]:
    return [_read(path, folder) for path in _paths(folder)]


def validate_all(folder: str = STYLES) -> List[health.Check]:
    try:
        paths = _paths(folder)
    except HelperError as problem:
        return [health.Check(health.FAIL, 'styles', str(problem))]
    checks = []
    if 'flat/pack.json' not in paths:
        checks.append(health.Check(health.FAIL, 'styles/flat', 'missing default flat/pack.json'))
    for path in paths:
        try:
            pack = _read(path, folder)
            checks.append(health.Check(health.OK, 'styles/' + pack.slug, pack.title))
        except HelperError as problem:
            checks.append(health.Check(health.FAIL, 'styles/' + path, str(problem)))
    return checks


def _paths(folder: str) -> List[str]:
    return [path for path in files.use().list_files(folder, ('pack.json',))
            if not any(part.startswith('_test-') for part in path.split('/')[:-1])]


def _read(path: str, folder: str) -> stylepack.StylePack:
    pack = stylepack.parse(files.use().read_text(posixpath.join(folder, path)))
    if path != pack.slug + '/pack.json':
        raise Refused('slug: {} must live at {}/pack.json'.format(path, pack.slug))
    return pack


def explain(rule: str, slug: str = 'flat', folder: str = STYLES) -> List[stylepack.Pitfall]:
    if rule not in RULE_IDS:
        raise Refused('rules.{}: unknown rule'.format(rule))
    return [pitfall for pitfall in load(slug, folder).pitfalls if pitfall.id == rule]


def camera_moves(slug: str = 'flat', folder: str = STYLES) -> Mapping[str, str]:
    return load(slug, folder).camera
