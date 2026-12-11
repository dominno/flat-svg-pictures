"""Use case: capture. A PNG of an SVG or HTML file at a moment of its animation, through the browser port."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

from ..core import capture as shots
from ..core import svg
from ..core.errors import Refused
from ..port import browser, files

PAGE_SIZE = (1280, 800)  # an HTML page without --width and --height


@dataclass(frozen=True)
class Captured:
    out: str
    width: int
    height: int
    scale: float
    at: float
    bytes: int


def run(source: str, out: str, size: Optional[Tuple[int, int]], scale: float, at: float,
        reduced_motion: bool) -> Captured:
    shot = shots.plan(source, out, size or _natural_size(source), scale, at, reduced_motion)
    written = browser.use().capture(shot)
    return Captured(shot.out, shot.width, shot.height, shot.scale, shot.at, written)


def _natural_size(source: str) -> Optional[Tuple[float, float]]:
    if not source.lower().endswith('.svg'):
        return PAGE_SIZE
    try:
        root = svg.parse(files.use().read_text(source))
    except Refused:
        return None
    width, height = svg.number(root.attrs.get('width')), svg.number(root.attrs.get('height'))
    return (width, height) if width and height else None


def run_range(source: str, out: str, size: Optional[Tuple[int, int]], scale: float, value: str,
              reduced_motion: bool) -> List[Captured]:
    planned = shots.series(source, out, size or _natural_size(source), scale, value, reduced_motion)
    return [Captured(shot.out, shot.width, shot.height, shot.scale, shot.at, browser.use().capture(shot))
            for shot in planned]
