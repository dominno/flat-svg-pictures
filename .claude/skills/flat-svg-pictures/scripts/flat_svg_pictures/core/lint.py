"""lint: judge SVG pictures against the style, motion and object rules. Pure: the texts and tokens are passed in."""
from __future__ import annotations

from typing import Dict, List, Mapping, Tuple

from . import lint_camera, lint_ink, lint_iso, lint_motion, lint_objects, lint_profile, lint_print, lint_style, svg
from .errors import Refused
from .findings import Finding
from . import lint_counts, lint_readtime
from .stylepack import FLAT, StylePack


def check_files(files: Mapping[str, str], tokens: Mapping[str, str], pack: StylePack = FLAT) -> List[Finding]:
    """Every finding for the files (path -> SVG text), sorted by path and line; tokens map names to colours."""
    allowed = set(tokens.values())
    parsed: Dict[str, svg.Element] = {}
    found: List[Finding] = []
    for path in sorted(files):
        try:
            parsed[path] = svg.parse(files[path])
        except Refused as problem:
            found.append(Finding(path, 1, 'xml', str(problem)))
            continue
        root = parsed[path]
        if 'data-style' in root.attrs and root.attrs['data-style'] != pack.slug:
            found.append(Finding(path, root.line, 'style', 'data-style="{}" does not match --style {}'.format(
                root.attrs['data-style'], pack.slug)))
        found += lint_style.check(path, root, allowed, pack)
        found += lint_motion.check(path, root, pack)
        found += lint_readtime.check(path, root, pack)
        found += lint_camera.check(path, root, pack)
        found += lint_profile.check(path, root, tokens, pack)
        found += lint_counts.check(path, root, pack)
        if pack.family == 'ink':
            found += lint_ink.check(path, root, tokens, pack)
        found += lint_iso.check(path, root, tokens, pack)
        if pack.family == 'print':
            found += lint_print.check(path, root, tokens, pack)
    found += lint_objects.check(parsed)
    return sorted((finding for finding in found if pack.enabled(finding.rule)), key=_order)


def _order(finding: Finding) -> Tuple[str, int, str]:
    return finding.path, finding.line, finding.rule


def errors(findings: List[Finding]) -> List[Finding]:
    return [finding for finding in findings if finding.level == 'error']
