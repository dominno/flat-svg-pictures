"""Read unambiguous JSON at a data boundary."""

import json
from typing import Dict, List, Tuple

from .errors import Refused


def read(text: str, label: str) -> dict:
    try:
        value = json.loads(text, object_pairs_hook=_unique)
    except ValueError as problem:
        raise Refused('{} is not valid JSON: {}'.format(label, problem)) from problem
    if not isinstance(value, dict):
        raise Refused('{} must be a JSON object'.format(label))
    return value


def _unique(items: List[Tuple[str, object]]) -> Dict[str, object]:
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('duplicate field: {}'.format(key))
        result[key] = value
    return result
