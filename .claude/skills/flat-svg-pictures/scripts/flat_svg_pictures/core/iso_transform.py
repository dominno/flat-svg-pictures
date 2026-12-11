"""Screen coordinates for polygon axis checks, including inherited SVG transforms."""
from __future__ import annotations

import math
import re
from typing import List, Tuple

from . import svg

Point = Tuple[float, float]
NUMBER = r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'
TRANSFORM = re.compile(r'(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^)]*)\)')


def points(element: svg.Element) -> List[Point]:
    text = element.attrs.get('points', '')
    if re.sub(NUMBER, '', text).strip(' ,\t\r\n'):
        return []
    values = [float(v) for v in re.findall(NUMBER, text)]
    if len(values) < 6 or len(values) % 2 or not all(math.isfinite(v) for v in values):
        return []
    result = list(zip(values[::2], values[1::2]))
    for current in (element, *svg.ancestors(element)):
        transform = current.attrs.get('transform', '')
        matches = list(TRANSFORM.finditer(transform))
        if TRANSFORM.sub('', transform).strip(' ,\t\r\n'):
            return []
        for match in reversed(matches):
            args = match.group(2)
            if re.sub(NUMBER, '', args).strip(' ,\t\r\n'):
                return []
            numbers = [float(v) for v in re.findall(NUMBER, args)]
            matrix = _matrix(match.group(1), numbers)
            if not matrix or not all(math.isfinite(v) for v in matrix):
                return []
            a, b, c, d, e, f = matrix
            result = [(a * x + c * y + e, b * x + d * y + f) for x, y in result]
    return result if all(math.isfinite(v) for point in result for v in point) else []


def _matrix(name: str, values: List[float]) -> Tuple[float, ...]:
    if not all(math.isfinite(v) for v in values):
        return ()
    if name == 'matrix' and len(values) == 6:
        return tuple(values)
    if name == 'translate' and len(values) in (1, 2):
        return 1, 0, 0, 1, values[0], values[1] if len(values) == 2 else 0
    if name == 'scale' and len(values) in (1, 2):
        return values[0], 0, 0, values[-1], 0, 0
    if name == 'rotate' and len(values) in (1, 3):
        angle = math.radians(values[0])
        c, s = math.cos(angle), math.sin(angle)
        x, y = values[1:] if len(values) == 3 else (0, 0)
        return c, s, -s, c, x - c * x + s * y, y - s * x - c * y
    if name in ('skewX', 'skewY') and len(values) == 1:
        t = math.tan(math.radians(values[0]))
        return (1, 0, t, 1, 0, 0) if name == 'skewX' else (1, t, 0, 1, 0, 0)
    return ()
