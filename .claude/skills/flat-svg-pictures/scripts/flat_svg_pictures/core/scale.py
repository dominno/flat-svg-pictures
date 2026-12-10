"""scale-check: one scale per class in a view. Each placed object carries data-class (its class, such as robot)
and data-s (the scale it is drawn at) on the group whose transform holds that scale. Pure."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from . import config, svg
from .findings import Finding


@dataclass(frozen=True)
class ScaleReport:
    classes: Dict[str, List[float]] = field(default_factory=dict)
    findings: List[Finding] = field(default_factory=list)


def check(root: svg.Element, path: str = '') -> ScaleReport:
    classes: Dict[str, List[float]] = {}
    where: Dict[str, List[str]] = {}
    findings: List[Finding] = []
    for element in svg.walk(root):
        name = element.attrs.get('data-class')
        if name is None:
            continue
        label = element.attrs.get('id') or element.attrs.get('data-object') or 'line {}'.format(element.line)
        try:
            mark = float(element.attrs.get('data-s', ''))
        except ValueError:
            findings.append(Finding(path, element.line, 'marks', '{} has data-class but no numeric data-s'.format(
                label)))
            continue
        drawn = svg.own_scale(element)
        if abs(drawn - mark) > 1e-6:
            findings.append(Finding(path, element.line, 'marks', '{} says data-s="{:g}" but its transform draws it '
                                                                 'at scale {:g}'.format(label, mark, drawn)))
        classes.setdefault(name, []).append(mark)
        where.setdefault(name, []).append('{} {:g}'.format(label, mark))
    if not classes and not findings:
        findings.append(Finding(path, root.line, 'marks', 'no element carries data-class and data-s: nothing was '
                                                          'checked; mark each placed object'))
    for name, scales in sorted(classes.items()):
        if max(scales) > min(scales) * (1 + config.SCALE_TOLERANCE):
            findings.append(Finding(path, root.line, 'scale', 'class {} is drawn at {} scales ({}); draw one class at '
                                                              'one scale per view'.format(name, len(set(scales)),
                                                                                         ', '.join(where[name]))))
    return ScaleReport(classes, findings)
