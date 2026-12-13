"""Palette check: how far apart a token file keeps its materials, their tones and the sign colours (CIE76)."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Iterator, Mapping, Tuple

from . import config
from .errors import Refused
from .look import delta_e

TONES = ('', '-shade', '-light')


@dataclass(frozen=True)
class Pair:
    kind: str  # material (two bases), tone (shade or light of two materials), sign (a base and a sign colour)
    first: str
    second: str
    first_value: str
    second_value: str
    delta_e: float
    minimum: float


@dataclass(frozen=True)
class PaletteReport:
    minimum: float
    tone_minimum: float
    sign_minimum: float
    materials: Tuple[str, ...]
    signs: Tuple[str, ...]
    pairs: Tuple[Pair, ...]

    @property
    def ok(self) -> bool:
        return not self.pairs


def check(tokens: Mapping[str, str], minimum: float = config.PALETTE_MIN) -> PaletteReport:
    """Every pair closer than its minimum, nearest first. Refused: no material, or a minimum outside (0, 200]."""
    if not 0 < minimum <= 200:
        raise Refused('--min must be above 0 and at most 200 Delta E, not {}'.format(minimum))
    opaque = {name: value[:7] for name, value in tokens.items() if len(value) == 7}
    materials = tuple(sorted(name for name in opaque if all(name + tone in opaque for tone in TONES[1:])))
    if not materials:
        raise Refused('no material in the token file: a material is <name>, <name>-shade and <name>-light')
    signs = tuple(sorted(name for name in opaque if name.startswith('sign-') and name != 'sign-ink'))
    found = list(_materials(opaque, materials, minimum)) + list(_tones(opaque, materials)) \
        + list(_signs(opaque, materials, signs))
    return PaletteReport(minimum, config.PALETTE_TONE_MIN, config.PALETTE_SIGN_MIN, materials, signs,
                         tuple(sorted(found, key=lambda pair: (pair.delta_e, pair.kind, pair.first, pair.second))))


def _pair(kind: str, names: Tuple[str, str], tokens: Mapping[str, str], minimum: float) -> Iterator[Pair]:
    first, second = sorted(names)
    distance = round(delta_e(tokens[first], tokens[second]), 2)
    if distance < minimum:
        yield Pair(kind, first, second, tokens[first], tokens[second], distance, minimum)


def _materials(tokens: Mapping[str, str], materials: Tuple[str, ...], minimum: float) -> Iterator[Pair]:
    for names in combinations(materials, 2):
        yield from _pair('material', names, tokens, minimum)


def _tones(tokens: Mapping[str, str], materials: Tuple[str, ...]) -> Iterator[Pair]:
    """Base against base is the material check; every other tone of one material against each tone of another."""
    for first, second in combinations(materials, 2):
        for one in TONES:
            for other in TONES:
                if one or other:
                    yield from _pair('tone', (first + one, second + other), tokens, config.PALETTE_TONE_MIN)


def _signs(tokens: Mapping[str, str], materials: Tuple[str, ...], signs: Tuple[str, ...]) -> Iterator[Pair]:
    for material in materials:
        for sign in signs:
            yield from _pair('sign', (material, sign), tokens, config.PALETTE_SIGN_MIN)
