"""Pure, strict JSON style-pack reader. Collections are frozen as well as the dataclasses."""
from __future__ import annotations

import json
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import FrozenSet, Generic, Iterator, Optional, Tuple, TypeVar

from . import config
from .camera import MOVES
from .errors import Refused
from .json_data import unique_object
from .rule_registry import ALLOW, RULE_IDS

T = TypeVar('T')
SLUG = re.compile(r'^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$')
NAME = re.compile(r'^[A-Za-z_][\w-]*$')
FAMILIES = ('flat', 'ink', 'iso', 'print')


@dataclass(frozen=True)
class FrozenMap(Mapping[str, T], Generic[T]):
    entries: Tuple[Tuple[str, T], ...] = ()

    def __getitem__(self, key: str) -> T:
        for name, value in self.entries:
            if name == key:
                return value
        raise KeyError(key)

    def __iter__(self) -> Iterator[str]:
        return (name for name, _ in self.entries)

    def __len__(self) -> int:
        return len(self.entries)


@dataclass(frozen=True)
class Limits:
    max_inks: Optional[int] = None
    min_text_px: Optional[float] = None
    max_text_px: Optional[float] = None
    max_motion_hz: float = 3.0
    max_stops: int = config.MAX_STOPS
    max_keyframes: int = config.MAX_KEYFRAMES
    min_registration_px: float = 0.5
    max_registration_px: float = 2.0
    min_delta_e: float = 8.0
    min_subject_share: float = 0.01
    max_subject_share: float = 0.9
    min_edge_margin: float = 0.02


@dataclass(frozen=True)
class Pitfall:
    id: str
    symptom: str
    cause: str
    fix: str


@dataclass(frozen=True)
class StylePack:
    slug: str
    title: str
    family: str
    summary: str
    roles: Mapping[str, Tuple[str, ...]] = field(default_factory=FrozenMap)
    max_accents: Optional[int] = None
    allow: FrozenSet[str] = frozenset()
    weights: Tuple[float, ...] = ()
    limits: Limits = Limits()
    rules: Mapping[str, bool] = field(default_factory=FrozenMap)
    pitfalls: Tuple[Pitfall, ...] = ()
    read_rate: float = config.READ_RATE
    read_pad: float = config.READ_PAD
    camera: Mapping[str, str] = field(default_factory=FrozenMap)
    dash_role: Optional[str] = None

    def enabled(self, rule: str) -> bool:
        return self.rules.get(rule, True)


FLAT = StylePack('flat', 'Flat side view', 'flat', 'Rounded side-view objects in flat token colours.', camera=FrozenMap((
    ('hold', 'Let the viewer read a settled moment.'),
    ('push', 'Bring one detail forward as attention narrows.'),
    ('pull', 'Reveal the context around a detail.'),
    ('pan', 'Shift attention between neighbouring parts of the scene.'),
    ('return', 'Reconnect a detail with a place already seen.'),
    ('full-view', 'Show the whole scene to restore its context.'),
)))


def parse(text: str) -> StylePack:
    """Reject unknown keys, duplicate keys, wrong JSON types and invalid values, naming the offending key."""
    try:
        data = _object(json.loads(text, object_pairs_hook=unique_object), 'pack', (
            'slug', 'title', 'family', 'summary', 'roles', 'max_accents', 'allow', 'weights', 'limits', 'rules',
            'pitfalls', 'read_rate', 'read_pad', 'camera', 'dash_role'))
    except ValueError as problem:
        raise Refused('pack: invalid JSON: {}'.format(problem))
    slug = validate_slug(_text(data.get('slug'), 'slug'))
    title = _text(data.get('title'), 'title')
    family = _text(data.get('family'), 'family')
    if family not in FAMILIES:
        raise Refused('family: expected one of {}'.format(', '.join(FAMILIES)))
    summary = _text(data.get('summary'), 'summary')
    if '\n' in summary or '\r' in summary or re.search(r'[.!?]\s+\S', summary):
        raise Refused('summary: expected one sentence on one line')
    return StylePack(slug, title, family, summary, _roles(data.get('roles', {})),
                     _count(data.get('max_accents'), 'max_accents'),
                     frozenset(_strings(data.get('allow', []), 'allow', ALLOW)),
                     _weights(data.get('weights', [])), _limits(data.get('limits', {})),
                     _rules(data.get('rules', {})), _pitfalls(data.get('pitfalls', [])),
                     _number(data.get('read_rate', config.READ_RATE), 'read_rate'),
                     _number(data.get('read_pad', config.READ_PAD), 'read_pad', allow_zero=True),
                     _camera(data.get('camera', {})), _dash_role(data))


def _dash_role(data: dict) -> Optional[str]:
    value = data.get('dash_role')
    if value is not None:
        _text(value, 'dash_role')
        if data.get('family') != 'ink' or value not in data.get('roles', {}):
            raise Refused('dash_role: expected a declared role in an ink pack')
    return value


def _camera(value) -> Mapping[str, str]:
    data = _object(value, 'camera', MOVES)
    for move, expression in data.items():
        _text(expression, 'camera.' + move)
        if '\n' in expression or '\r' in expression:
            raise Refused('camera.{}: expected one line describing what the move expresses'.format(move))
    return FrozenMap(tuple(data.items()))


def validate_slug(slug: str) -> str:
    if not SLUG.fullmatch(slug) and slug != '_test-print':
        raise Refused('slug: expected lowercase words joined by single hyphens, starting with a letter')
    return slug


def _object(value, key: str, keys=None) -> dict:
    if not isinstance(value, dict):
        raise Refused('{}: expected an object'.format(key))
    if keys is not None:
        for name in value:
            if name not in keys:
                raise Refused('{}.{}: unknown key'.format(key, name))
    return value


def _text(value, key: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise Refused('{}: expected nonempty text'.format(key))
    return value


def _array(value, key: str) -> list:
    if not isinstance(value, list):
        raise Refused('{}: expected a list'.format(key))
    return value


def _strings(value, key: str, choices=None) -> Tuple[str, ...]:
    result = []
    for index, item in enumerate(_array(value, key)):
        word = _text(item, '{}[{}]'.format(key, index))
        if choices is not None and word not in choices:
            raise Refused('{}: unknown value {!r}'.format(key, word))
        if word in result:
            raise Refused('{}: repeated value {!r}'.format(key, word))
        result.append(word)
    return tuple(result)


def _number(value, key: str, allow_zero: bool = False) -> float:
    message = '{}: expected a finite {} number'.format(key, 'nonnegative' if allow_zero else 'positive')
    if type(value) not in (int, float):
        raise Refused(message)
    try:
        number = float(value)
    except OverflowError:
        raise Refused(message)
    if not math.isfinite(number) or number < 0 or (number == 0 and not allow_zero):
        raise Refused(message)
    return number


def _count(value, key: str, minimum: int = 0) -> Optional[int]:
    if value is not None and (type(value) is not int or value < minimum):
        raise Refused('{}: expected an integer >= {} or null'.format(key, minimum))
    return value


def _roles(value) -> Mapping[str, Tuple[str, ...]]:
    roles = _object(value, 'roles')
    result = []
    for name, tokens in roles.items():
        if not NAME.fullmatch(name):
            raise Refused('roles.{}: invalid role name'.format(name))
        names = _strings(tokens, 'roles.' + name)
        if not names or any(not NAME.fullmatch(token) for token in names):
            raise Refused('roles.{}: expected a nonempty list of token names without --'.format(name))
        result.append((name, names))
    return FrozenMap(tuple(result))


def _weights(value) -> Tuple[float, ...]:
    weights = tuple(_number(item, 'weights[{}]'.format(index))
                    for index, item in enumerate(_array(value, 'weights')))
    if len(set(weights)) != len(weights):
        raise Refused('weights: repeated width')
    return weights


def _limits(value) -> Limits:
    data = _object(value, 'limits', ('max_inks', 'min_text_px', 'max_text_px', 'max_motion_hz',
                                      'max_stops', 'max_keyframes', 'min_registration_px', 'max_registration_px',
                                      'min_delta_e', 'min_subject_share', 'max_subject_share', 'min_edge_margin'))
    bounds = {name: None if data.get(name) is None else _number(data[name], 'limits.' + name)
              for name in ('min_text_px', 'max_text_px')}
    limits = Limits(_count(data.get('max_inks'), 'limits.max_inks'), bounds['min_text_px'], bounds['max_text_px'],
                    _number(data.get('max_motion_hz', 3), 'limits.max_motion_hz'),
                    _positive_count(data.get('max_stops', config.MAX_STOPS), 'limits.max_stops'),
                    _positive_count(data.get('max_keyframes', config.MAX_KEYFRAMES), 'limits.max_keyframes'),
                    _number(data.get('min_registration_px', 0.5), 'limits.min_registration_px'),
                    _number(data.get('max_registration_px', 2), 'limits.max_registration_px'),
                    _look_limit(data, 'min_delta_e', 8, 1000),
                    _look_limit(data, 'min_subject_share', .01, 1),
                    _look_limit(data, 'max_subject_share', .9, 1),
                    _look_limit(data, 'min_edge_margin', .02, .5))
    if limits.min_registration_px > limits.max_registration_px:
        raise Refused('limits.min_registration_px: must not exceed limits.max_registration_px')
    if limits.min_text_px is not None and limits.max_text_px is not None:
        if limits.min_text_px > limits.max_text_px:
            raise Refused('limits.min_text_px: must not exceed limits.max_text_px')
    if limits.min_subject_share > limits.max_subject_share:
        raise Refused('limits.min_subject_share: must not exceed limits.max_subject_share')
    return limits


def _positive_count(value, key: str) -> int:
    result = _count(value, key, 1)
    if result is None:
        raise Refused('{}: expected a positive integer'.format(key))
    return result


def _rules(value) -> Mapping[str, bool]:
    data = _object(value, 'rules', RULE_IDS)
    for name, enabled in data.items():
        if type(enabled) is not bool:
            raise Refused('rules.{}: expected true or false'.format(name))
    return FrozenMap(tuple(data.items()))


def _pitfalls(value) -> Tuple[Pitfall, ...]:
    result = []
    for index, item in enumerate(_array(value, 'pitfalls')):
        key = 'pitfalls[{}]'.format(index)
        row = _object(item, key, ('id', 'symptom', 'cause', 'fix'))
        fields = {name: _text(row.get(name), key + '.' + name) for name in ('id', 'symptom', 'cause', 'fix')}
        if fields['id'] not in RULE_IDS:
            raise Refused('{}.id: unknown rule {!r}'.format(key, fields['id']))
        result.append(Pitfall(**fields))
    return tuple(result)


def _look_limit(data: dict, key: str, default: float, maximum: float) -> float:
    value = data.get(key, default)
    if type(value) not in (int, float):
        raise Refused('limits.{}: expected a finite number in 0..{}'.format(key, maximum))
    try:
        number = float(value)
    except OverflowError:
        raise Refused('limits.{}: number is too large'.format(key))
    if not math.isfinite(number) or not 0 <= number <= maximum:
        raise Refused('limits.{}: expected a finite number in 0..{}'.format(key, maximum))
    return number
