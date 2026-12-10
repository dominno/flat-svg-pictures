"""Use case: scale-check. One scale per class in a view."""
from __future__ import annotations

import posixpath

from ..core import scale, svg
from ..port import files


def run(path: str) -> scale.ScaleReport:
    return scale.check(svg.parse(files.use().read_text(path)), posixpath.basename(path))
