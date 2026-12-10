"""lint: judge SVG pictures against the style, motion and object rules. Pure: the texts and tokens are passed in."""
from __future__ import annotations

from typing import Dict, List, Mapping, Tuple

from . import lint_motion, lint_objects, lint_poster, lint_style, style_card, svg
from .errors import Refused
from .findings import Finding


def check_files(files: Mapping[str, str], tokens: Mapping[str, str],
                profile: str = style_card.DIAGRAM) -> List[Finding]:
    """Every finding for the files (path -> SVG text), sorted by path and line; tokens map names to colours."""
    if profile not in style_card.PROFILES:
        raise Refused('unknown lint profile: {}'.format(profile))
    allowed = set(tokens.values())
    parsed: Dict[str, svg.Element] = {}
    found: List[Finding] = []
    for path in sorted(files):
        try:
            parsed[path] = svg.parse(files[path])
        except Refused as problem:
            found.append(Finding(path, 1, 'xml', str(problem)))
            continue
        found += lint_style.check(path, parsed[path], allowed)
        found += lint_motion.check(path, parsed[path])
        if profile == style_card.POSTER:
            found += lint_poster.check(path, parsed[path])
    found += lint_objects.check(parsed)
    return sorted(found, key=_order)


def _order(finding: Finding) -> Tuple[str, int, str]:
    return finding.path, finding.line, finding.rule


def errors(findings: List[Finding]) -> List[Finding]:
    return [finding for finding in findings if finding.level == 'error']
