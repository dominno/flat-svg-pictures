"""Poster composition checks: explicit editable planes, back to front."""

from typing import List

from . import config, svg
from .findings import Finding

PLANES = ('background', 'subject', 'foreground')
_HEADER = ('title', 'desc', 'metadata', 'style')
_ART = ('rect', 'circle', 'ellipse', 'line', 'polygon', 'polyline', 'path')


def check(path: str, root: svg.Element) -> List[Finding]:
    if 'data-object' in root.attrs or not root.attrs.get('data-view', '').strip():
        return [Finding(path, root.line, 'poster-view', 'a poster must be a view with a non-empty data-view')]
    tagged = [item for item in svg.walk(root) if 'data-plane' in item.attrs]
    actual = [item.attrs['data-plane'] for item in tagged if item.parent is root and item.tag == 'g']
    if tuple(actual) != PLANES or len(tagged) != len(PLANES):
        return [Finding(path, root.line, 'poster-planes', 'use three top-level g planes in order: {}'
                        .format(', '.join(PLANES)))]
    findings = []
    for item in root.children:
        if item in tagged:
            if not (item.attrs['data-plane'] == 'foreground' or any(e.tag in _ART for e in svg.walk(item))):
                findings.append(Finding(path, item.line, 'poster-plane-empty', 'this plane needs vector artwork'))
        elif item.tag not in _HEADER and not (item.tag == 'g' and config.CAPTIONS in svg.classes(item)):
            findings.append(Finding(path, item.line, 'poster-unplaced', 'put visual elements inside a poster plane'))
    return findings
