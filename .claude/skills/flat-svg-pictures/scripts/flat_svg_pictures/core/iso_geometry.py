"""World-space isometric surfaces. No files, rendering or scene parsing."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Tuple

Point = Tuple[float, float]
Vertex = Tuple[float, float, float]


@dataclass(frozen=True)
class Face:
    vertices: Tuple[Vertex, ...]
    side: str
    material: str
    bias: float = 0
    curved: bool = False
    cut: bool = False
    hatch: bool = False
    support_depth: Optional[float] = None

    @property
    def depth(self) -> float:
        return (self.support_depth if self.support_depth is not None else
                sum(sum(vertex) for vertex in self.vertices) / len(self.vertices))


def project(vertex: Vertex) -> Point:
    """x down-right, y down-left, z up; horizontal axes exactly 30 degrees."""
    x, y, z = vertex
    return (x - y) * math.sqrt(3) / 2, (x + y) / 2 - z


def clip(points: List[Point], axis: int, limit: float, below: bool = True) -> List[Point]:
    """Clip a footprint against one world-axis plane (also used for filled hatch strips)."""
    result: List[Point] = []
    for start, end in zip(points, points[1:] + points[:1]):
        a, b = start[axis] - limit, end[axis] - limit
        inside_a, inside_b = (a <= 0, b <= 0) if below else (a >= 0, b >= 0)
        if inside_a:
            result.append(start)
        if inside_a != inside_b:
            t = a / (a - b)
            result.append((start[0] + t * (end[0] - start[0]), start[1] + t * (end[1] - start[1])))
    return _clean(result)


def _clean(points: List[Point]) -> List[Point]:
    result: List[Point] = []
    for point in points:
        if not result or math.dist(result[-1], point) > 1e-8:
            result.append(point)
    if len(result) > 1 and math.dist(result[0], result[-1]) < 1e-8:
        result.pop()
    return result


def surface(points: List[Point], z: float, material: str, bias: float,
            curved: bool, cut: bool) -> List[Face]:
    if len(points) < 3:
        return []
    face = Face(tuple((x, y, z) for x, y in points), 'top', material, bias, curved, cut)
    return [face] + (hatches(points, z, material, bias, curved) if cut else [])


def hatches(points: List[Point], z: float, material: str, bias: float, curved: bool) -> List[Face]:
    """Filled, axis-aligned strips; no stroke, pattern, transparency or extra ink."""
    lo, hi = min(x for x, _ in points), max(x for x, _ in points)
    pitch = max((hi - lo) / 8, 0.001)
    result = []
    support = sum(x + y + z for x, y in points) / len(points)
    for index in range(8):
        start = lo + (index + 0.3) * pitch
        strip = clip(clip(points, 0, start, False), 0, start + pitch * 0.16)
        if len(strip) >= 3:
            result.append(Face(tuple((x, y, z) for x, y in strip), 'top', material, bias,
                               curved, True, True, support))
    return result


def walls(points: List[Point], bottom: float, top: float, material: str,
          bias: float, curved: bool, cut_axis: int = -1, cut_limit: float = 0) -> List[Face]:
    result = []
    for a, b in zip(points, points[1:] + points[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        if dy - dx <= 1e-8:  # outward normal (dy, -dx), rear surfaces hidden
            continue
        side = 'right' if dy > -dx else 'left'
        is_cut = cut_axis >= 0 and abs(a[cut_axis] - cut_limit) < 1e-8 and abs(b[cut_axis] - cut_limit) < 1e-8
        vertices = ((a[0], a[1], bottom), (b[0], b[1], bottom),
                    (b[0], b[1], top), (a[0], a[1], top))
        result.append(Face(vertices, side, material, bias, curved, is_cut))
        if is_cut:
            result += wall_hatches(result[-1])
    return result


def wall_hatches(face: Face) -> List[Face]:
    a, b, _, d = face.vertices
    rise = d[2] - a[2]
    result = []
    for index in range(6):
        low = a[2] + rise * (index + 0.3) / 6
        high = low + rise * 0.16 / 6
        vertices = ((a[0], a[1], low), (b[0], b[1], low),
                    (b[0], b[1], high), (a[0], a[1], high))
        result.append(Face(vertices, face.side, face.material, face.bias, face.curved, True, True, face.depth))
    return result


def extrude(points: List[Point], bottom: float, height: float, material: str,
            bias: float = 0, curved: bool = False, cut: Tuple[int, float, int] = (-1, 0, 1)) -> List[Face]:
    """A stair cut retreats from the selected positive side as its height rises."""
    axis, amount, steps = cut
    result = []
    maximum = max(p[axis] for p in points) if axis >= 0 else 0
    for index in range(steps):
        low, high = bottom + height * index / steps, bottom + height * (index + 1) / steps
        limit = maximum - amount * index / (steps - 1) if axis >= 0 else maximum
        footprint = clip(points, axis, limit) if axis >= 0 else points
        result += walls(footprint, low, high, material, bias, curved, axis if index else -1, limit)
        if index == steps - 1:
            result += surface(footprint, high, material, bias, curved, axis >= 0)
        else:
            next_limit = maximum - amount * (index + 1) / (steps - 1)
            tread = clip(footprint, axis, next_limit, False)
            result += surface(tread, high, material, bias, curved, True)
    return result
