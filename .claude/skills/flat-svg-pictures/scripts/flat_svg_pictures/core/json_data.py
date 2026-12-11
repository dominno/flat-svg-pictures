"""Shared strict JSON object hook for data-only inputs."""
from .errors import Refused


def unique_object(pairs) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise Refused('{}: duplicate key'.format(key))
        result[key] = value
    return result
