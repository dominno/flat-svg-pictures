"""Read an ink specification and write its deterministic SVG fragment through the files port."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Optional

from ..core import stroke
from ..core.errors import Refused
from ..port import files
from . import stylepacks


@dataclass(frozen=True)
class StrokeResult:
    written: str
    style: str
    fragment: str


def run(spec_path: str, out: str, style: Optional[str] = None) -> StrokeResult:
    try:
        spec = json.loads(files.use().read_text(spec_path))
    except ValueError as problem:
        raise Refused('{} is not JSON: {}'.format(spec_path, problem))
    if not isinstance(spec, dict):
        raise Refused('stroke spec must hold one JSON object')
    selected = style if style is not None else spec.get('style')
    if not isinstance(selected, str):
        raise Refused('select an ink pack with --style or the spec style field')
    if style is not None and 'style' in spec and spec['style'] != style:
        raise Refused('spec style does not match --style')
    fragment = stroke.render(spec, stylepacks.load(selected))
    files.use().write_text(out, fragment)
    return StrokeResult(out, selected, fragment)
