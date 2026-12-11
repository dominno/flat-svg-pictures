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
    """Line, quadratic and cubic paths; unsupported arcs/subpaths are reported, never guessed."""
    parts = re.findall(r'[A-Za-z]|' + NUMBER, text)
    if re.sub(r'[MmLlHhVvQqCcZzSsTt]|' + NUMBER, '', text).strip(' ,\n\t'):
        raise Refused('look supports path M/L/H/V/Q/C/S/T/Z; split subpaths before measuring')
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
        count = {'M':2, 'L':2, 'H':1, 'V':1, 'Q':4, 'C':6, 'S':4, 'T':2}.get(kind, 0)
        if not count or index+count > len(parts):
            raise Refused('malformed look path')
        values = _coordinates(parts[index:index+count])
        index += count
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
