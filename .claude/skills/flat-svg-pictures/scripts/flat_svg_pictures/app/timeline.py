"""Use case: timeline. Turn a story timeline spec into CSS: print it, write it, or splice it into an SVG."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import List, Optional

from ..core import timeline as story
from ..core import draw, lint_camera, reactions
from ..core.errors import Refused
from ..port import files


@dataclass(frozen=True)
class TimelineResult:
    name: str
    duration: float
    arrivals: List[story.Arrival]
    stops: int
    written: str  # the file written, or '' when the CSS is only returned
    css: str
    loop: bool = True  # False: the plan plays once and holds its end pose


def run(spec_path: str, out: Optional[str], into: Optional[str]) -> TimelineResult:
    try:
        spec = json.loads(files.use().read_text(spec_path))
    except ValueError as problem:
        raise Refused('{} is not JSON: {}'.format(spec_path, problem))
    if not isinstance(spec, dict):
        raise Refused('{} must hold one JSON object'.format(spec_path))
    plan = story.plan(spec)
    written = ''
    if into:
        document = files.use().read_text(into)
        if 'camera' in spec:
            lint_camera.validate(document, plan.name)
        reactions.validate(document, plan.targets)
        if 'draw' in spec:
            draw.validate(document, draw.parse(spec['draw'], plan.duration))
        files.use().write_text(into, story.splice(document, plan.name, plan.css))
        written = into
    elif out:
        files.use().write_text(out, plan.css + '\n')
        written = out
    return TimelineResult(plan.name, plan.duration, plan.arrivals, plan.stops, written, plan.css, plan.loop)
