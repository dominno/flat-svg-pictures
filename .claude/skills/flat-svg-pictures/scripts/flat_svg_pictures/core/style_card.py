"""Versioned style metadata. No file access and no per-style code."""

import json
import re
from dataclasses import dataclass
from typing import Dict, List, Tuple

from .errors import Refused

DIAGRAM = 'diagram'
POSTER = 'poster'
PROFILES = (DIAGRAM, POSTER)
_FIELDS = {'schema_version', 'id', 'title', 'profile', 'tokens'}
_SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
_TOKEN_FILE = re.compile(r'[a-z0-9]+(?:[-_][a-z0-9]+)*\.(?:css|json)')


@dataclass(frozen=True)
class StyleCard:
    id: str
    title: str
    profile: str
    tokens: str


def is_style_id(value: str) -> bool:
    return len(value) <= 64 and _SLUG.fullmatch(value) is not None


def parse(text: str) -> StyleCard:
    try:
        raw = json.loads(text, object_pairs_hook=_unique)
    except ValueError as problem:
        raise Refused('style card is not valid JSON: {}'.format(problem)) from problem
    if not isinstance(raw, dict) or set(raw) != _FIELDS:
        raise Refused('style card fields must be exactly: {}'.format(', '.join(sorted(_FIELDS))))
    if type(raw['schema_version']) is not int or raw['schema_version'] != 1:
        raise Refused('style card schema_version must be 1')
    ident, title, profile, tokens = (raw[name] for name in ('id', 'title', 'profile', 'tokens'))
    if not all(isinstance(value, str) for value in (ident, title, profile, tokens)):
        raise Refused('style id, title, profile and tokens must be strings')
    if not is_style_id(ident) or not title.strip() or len(title) > 100:
        raise Refused('style card needs a lower-case slug id and a non-empty title (100 characters maximum)')
    if profile not in PROFILES:
        raise Refused('unknown style profile: {}; choose {}'.format(profile, ' or '.join(PROFILES)))
    if not _TOKEN_FILE.fullmatch(tokens):
        raise Refused('tokens must name a .css or .json file beside the style card, without a path')
    return StyleCard(ident, title, profile, tokens)


def _unique(items: List[Tuple[str, object]]) -> Dict[str, object]:
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('duplicate field: {}'.format(key))
        result[key] = value
    return result
