"""Use case: lint. Read every SVG under a folder (or one file) and the token file, and judge them."""
from __future__ import annotations

import posixpath
from dataclasses import dataclass, field
from typing import Dict, List

from ..core import lint as rules
from ..core import style_card
from ..core.errors import Failed
from ..core.findings import WARNING, Finding
from ..port import files, tokens
from . import style_cards


@dataclass(frozen=True)
class LintReport:
    files: int
    findings: List[Finding] = field(default_factory=list)

    @property
    def errors(self) -> int:
        return sum(1 for finding in self.findings if finding.level != WARNING)

    @property
    def warnings(self) -> int:
        return sum(1 for finding in self.findings if finding.level == WARNING)


def run(target: str, tokens_path: str) -> LintReport:
    return _check(target, tokens.use().load(tokens_path), style_card.DIAGRAM)


def run_with_style(target: str, style_path: str) -> LintReport:
    style = style_cards.load(style_path)
    return _check(target, style.palette, style.card.profile)


def _check(target: str, palette: Dict[str, str], profile: str) -> LintReport:
    texts = read_svgs(target)
    return LintReport(len(texts), rules.check_files(texts, palette, profile))


def read_svgs(target: str) -> Dict[str, str]:
    """path -> text of the SVG files: every *.svg under a folder (paths relative to it), or the one file."""
    store = files.use()
    if store.is_folder(target):
        texts = {path: store.read_text(posixpath.join(target, path)) for path in store.list_files(target, ('*.svg',))}
    else:
        texts = {posixpath.basename(target): store.read_text(target)}
    if not texts:
        raise Failed('no .svg file under {}: nothing was checked'.format(target))
    return texts
