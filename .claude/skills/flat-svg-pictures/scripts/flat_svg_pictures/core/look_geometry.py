"""Source geometry for look: affine transforms and filled outlines, never browser pixels."""
from __future__ import annotations

import math
import re
from typing import List, Tuple
from . import svg
from .errors import Refused

Point = Tuple[float, float]
Matrix = Tuple[float, float, float, float, float, float]
IDENTITY: Matrix = (1, 0, 0, 1, 0, 0)
NUMBER = r'[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?'


def numbers(text: str) -> List[float]:
    if re.sub(NUMBER, '', text).strip(' ,\t\r\n'):
        raise Refused('unsupported geometry number: ' + text)
    values = [float(part) for part in re.findall(NUMBER, text)]
    if not all(math.isfinite(value) for value in values):
        raise Refused('geometry numbers must be finite')
    return values


def multiply(a: Matrix, b: Matrix) -> Matrix:
    return (a[0]*b[0]+a[2]*b[1], a[1]*b[0]+a[3]*b[1], a[0]*b[2]+a[2]*b[3],
            a[1]*b[2]+a[3]*b[3], a[0]*b[4]+a[2]*b[5]+a[4], a[1]*b[4]+a[3]*b[5]+a[5])


def transform(text: str) -> Matrix:
    if text.strip() == 'none':
        return IDENTITY
    result = IDENTITY
    pattern = r'([A-Za-z]+)\s*\(([^)]*)\)'
    if re.sub(pattern, '', text).strip(' ,\t\n'):
        raise Refused('unsupported transform: ' + text)
    for name, body in re.findall(pattern, text):
        values = numbers(body.replace('px', '').replace('deg', ''))
        result = multiply(result, _operation(name, values))
    return result


def _operation(name: str, v: List[float]) -> Matrix:
    if name == 'matrix' and len(v) == 6:
        return (v[0], v[1], v[2], v[3], v[4], v[5])
    if name in ('translate', 'translateX', 'translateY') and 1 <= len(v) <= 2:
        return (1, 0, 0, 1, 0 if name == 'translateY' else v[0],
                v[0] if name == 'translateY' else v[1] if len(v) == 2 else 0)
    if name == 'scale' and 1 <= len(v) <= 2:
        return (v[0], 0, 0, v[-1], 0, 0)
    if name in ('scaleX', 'scaleY') and len(v) == 1:
        return (v[0], 0, 0, 1, 0, 0) if name == 'scaleX' else (1, 0, 0, v[0], 0, 0)
    if name == 'rotate' and len(v) in (1, 3):
        c, s = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
        x, y = (v[1], v[2]) if len(v) == 3 else (0, 0)
        return (c, s, -s, c, x-c*x+s*y, y-s*x-c*y)
    if name in ('skewX', 'skewY') and len(v) == 1:
        t = math.tan(math.radians(v[0]))
        return (1, t if name == 'skewY' else 0, t if name == 'skewX' else 0, 1, 0, 0)
    if name == 'none' and not v:
        return IDENTITY
    raise Refused('unsupported transform operation: ' + name)


def apply(matrix: Matrix, point: Point) -> Point:
    a, b, c, d, e, f = matrix
    x, y = point
    point = a*x+c*y+e, b*x+d*y+f
    if not all(math.isfinite(value) for value in point):
        raise Refused('transformed coordinates must be finite')
    return point


def outline(element: svg.Element) -> List[Point]:
    a = element.attrs
    def n(key: str, default: str = '0') -> float:
        values = numbers(a.get(key, default).strip().removesuffix('px'))
        if len(values) != 1:
            raise Refused('expected one length: ' + key)
        return values[0]
    if element.tag == 'rect':
        x, y, w, h = n('x'), n('y'), n('width'), n('height')
        rx, ry = min(n('rx', a.get('ry', '0')), w/2), min(n('ry', a.get('rx', '0')), h/2)
        if min(w, h, rx, ry) < 0:
            raise Refused('negative rectangle size')
        if rx == 0 or ry == 0:
            return [(x,y), (x+w,y), (x+w,y+h), (x,y+h)]
        return [(cx+rx*math.cos(t), cy+ry*math.sin(t))
                for cx, cy, angle in ((x+w-rx,y+ry,-90), (x+w-rx,y+h-ry,0),
                                      (x+rx,y+h-ry,90), (x+rx,y+ry,180))
                for t in (math.radians(angle+i*90/16) for i in range(17))]
    if element.tag in ('circle', 'ellipse'):
        rx, ry = (n('r'), n('r')) if element.tag == 'circle' else (n('rx'), n('ry'))
        if min(rx, ry) < 0:
            raise Refused('negative ellipse radius')
        return [(n('cx')+rx*math.cos(i*math.pi/32), n('cy')+ry*math.sin(i*math.pi/32)) for i in range(64)]
    if element.tag in ('polygon', 'polyline'):
        values = numbers(a.get('points', ''))
        if len(values) % 2 or len(values) < 6:
            raise Refused('filled polygon needs at least three coordinate pairs')
        return list(zip(values[::2], values[1::2]))
    if element.tag == 'path':
        return path(a.get('d', ''))
    raise Refused('unsupported filled geometry: ' + element.tag)


def path(text: str) -> List[Point]:
    """Line, quadratic, cubic and arc paths (each arc as cubics of at most 90 degrees); subpaths are reported, never
    guessed."""
    parts = _parts(text)
    if not parts or parts[0] not in ('M', 'm'):
        raise Refused('path must begin with a move')
    points: List[Point] = []
    current, control, command, index, previous = (0.0, 0.0), (0.0, 0.0), '', 0, ''
    while index < len(parts):
        if parts[index].isalpha():
            command, index = parts[index], index+1
        kind = command.upper()
        if kind == 'Z':
            if not points:
                raise Refused('path close before move')
            current, command = points[0], ''
            continue
        count = COUNTS.get(kind, 0)
        if not count or index+count > len(parts):
            raise Refused('malformed look path')
        values = _coordinates(parts[index:index+count])
        index += count
        if kind == 'A':
            current = control = _arc_to(points, current, values, command.islower())
            previous = kind
            continue
        pairs = [(values[i]+(current[0] if command.islower() else 0),
                  values[i+1]+(current[1] if command.islower() else 0)) for i in range(0, count-1, 2)]
        if kind == 'M':
            if points:
                raise Refused('look cannot measure compound path holes; split subpaths')
            points.append(pairs[0])
            command = 'l' if command.islower() else 'L'
        elif kind in ('L', 'H', 'V'):
            end = pairs[0] if kind == 'L' else ((values[0]+(current[0] if command.islower() else 0),current[1])
                    if kind == 'H' else (current[0],values[0]+(current[1] if command.islower() else 0)))
            points.append(end)
        else:
            reflected = (2*current[0]-control[0], 2*current[1]-control[1])
            if kind in ('S', 'T'):
                pairs.insert(0, reflected if previous in (('C','S') if kind == 'S' else ('Q','T')) else current)
            points.extend(_curve([current]+pairs))
            control = pairs[-2]
        current, previous = points[-1], kind
    if len(points) < 3:
        raise Refused('filled path needs an area')
    return points


def _arc_to(points: List[Point], current: Point, values: List[float], relative: bool) -> Point:
    """Append the sampled arc from current (rx ry angle large sweep x y) to points; its end point."""
    end = (values[5]+(current[0] if relative else 0), values[6]+(current[1] if relative else 0))
    for cubic in arc(current, values[0], values[1], values[2], values[3] != 0, values[4] != 0, end):
        points.extend(_curve(cubic))
    if not points or points[-1] != end:
        points.append(end)
    return end


COUNTS = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'Q': 4, 'C': 6, 'S': 4, 'T': 2, 'A': 7}
SUPPORTED = 'look supports path M/L/H/V/Q/C/S/T/A/Z; split subpaths before measuring'


def _parts(text: str) -> List[str]:
    """The commands and numbers of a path; an arc's two flags are single digits, so 'a5 5 0 011 1' reads."""
    parts: List[str] = []
    at, command, count = 0, '', 0
    letter, flag, number = re.compile(r'[A-Za-z]'), re.compile(r'[01]'), re.compile(NUMBER)
    while True:
        while at < len(text) and text[at] in ' ,\t\r\n':
            at += 1
        if at >= len(text):
            return parts
        found = letter.match(text, at)
        if found:
            if found.group().upper() not in COUNTS and found.group().upper() != 'Z':
                raise Refused(SUPPORTED)
            command, count = found.group().upper(), 0
        else:
            found = (flag if command == 'A' and count % 7 in (3, 4) else number).match(text, at)
            if not found:
                raise Refused(SUPPORTED)
            count += 1
        parts.append(found.group())
        at = found.end()


def arc(start: Point, rx: float, ry: float, angle: float, large: bool, sweep: bool, end: Point) -> List[List[Point]]:
    """The cubic Beziers (start, two controls, end) of one SVG elliptical arc, each at most 90 degrees: the
    endpoint-to-centre conversion of SVG 1.1 F.6.5 with the radius correction of F.6.6. No cubic when the ends meet;
    one straight cubic when a radius is zero."""
    if start == end:
        return []
    rx, ry = abs(rx), abs(ry)
    if rx == 0 or ry == 0:
        return [[start, start, end, end]]
    cos, sin = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    dx, dy = (start[0]-end[0])/2, (start[1]-end[1])/2
    x1, y1 = cos*dx+sin*dy, -sin*dx+cos*dy
    grow = x1*x1/(rx*rx) + y1*y1/(ry*ry)
    if grow > 1:
        rx, ry = rx*math.sqrt(grow), ry*math.sqrt(grow)
    square = max(0.0, (rx*rx*ry*ry - rx*rx*y1*y1 - ry*ry*x1*x1) / (rx*rx*y1*y1 + ry*ry*x1*x1))
    root = math.sqrt(square) * (-1 if large == sweep else 1)
    cx1, cy1 = root*rx*y1/ry, -root*ry*x1/rx
    centre = (cos*cx1-sin*cy1+(start[0]+end[0])/2, sin*cx1+cos*cy1+(start[1]+end[1])/2)
    theta = math.atan2((y1-cy1)/ry, (x1-cx1)/rx)
    delta = math.atan2((-y1-cy1)/ry, (-x1-cx1)/rx) - theta
    if sweep and delta < 0:
        delta += 2*math.pi
    elif not sweep and delta > 0:
        delta -= 2*math.pi
    pieces = max(1, math.ceil(abs(delta)/(math.pi/2) - 1e-9))
    step = delta/pieces
    handle = 4/3*math.tan(step/4)

    def at(t: float, scale: float = 0.0) -> Point:
        # A point of the ellipse at parameter t, moved along its tangent by `scale` of the handle length.
        ex, ey = rx*(math.cos(t) - scale*math.sin(t)), ry*(math.sin(t) + scale*math.cos(t))
        return centre[0]+cos*ex-sin*ey, centre[1]+sin*ex+cos*ey
    cubics = []
    for piece in range(pieces):
        a, b = theta+piece*step, theta+(piece+1)*step
        cubics.append([at(a), at(a, handle), at(b, -handle), at(b)])
    cubics[0][0], cubics[-1][3] = start, end
    return cubics


def _curve(points: List[Point]) -> List[Point]:
    result = []
    for index in range(1, 33):
        t, row = index/32, points
        while len(row) > 1:
            row = [((1-t)*a[0]+t*b[0], (1-t)*a[1]+t*b[1]) for a,b in zip(row,row[1:])]
        result.append(row[0])
    return result


def bounds(points: List[Point]) -> Tuple[float, float, float, float]:
    return min(p[0] for p in points), min(p[1] for p in points), max(p[0] for p in points), max(p[1] for p in points)


def touches(a: List[Point], b: List[Point]) -> bool:
    ax, ay, ar, ab = bounds(a)
    bx, by, br, bb = bounds(b)
    if ar < bx-1e-8 or br < ax-1e-8 or ab < by-1e-8 or bb < ay-1e-8:
        return False
    if _inside(a[0], b) or _inside(b[0], a):
        return True
    return any(_crosses(p,q,r,s) for p,q in zip(a,a[1:]+a[:1]) for r,s in zip(b,b[1:]+b[:1]))


def _cross(a: Point, b: Point, c: Point) -> float:
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def _crosses(a: Point, b: Point, c: Point, d: Point) -> bool:
    if max(a[0],b[0]) < min(c[0],d[0])-1e-8 or max(c[0],d[0]) < min(a[0],b[0])-1e-8:
        return False
    if max(a[1],b[1]) < min(c[1],d[1])-1e-8 or max(c[1],d[1]) < min(a[1],b[1])-1e-8:
        return False
    return _cross(a,b,c)*_cross(a,b,d) <= 1e-8 and _cross(c,d,a)*_cross(c,d,b) <= 1e-8


def _inside(p: Point, polygon: List[Point]) -> bool:
    inside = False
    for a,b in zip(polygon,polygon[1:]+polygon[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]):
            if p[0] < (b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:
                inside = not inside
    return inside


def _coordinates(parts: List[str]) -> List[float]:
    try:
        values = [float(value) for value in parts]
    except ValueError:
        raise Refused('malformed look path coordinates')
    if not all(math.isfinite(v) for v in values):
        raise Refused('path numbers must be finite')
    return values
