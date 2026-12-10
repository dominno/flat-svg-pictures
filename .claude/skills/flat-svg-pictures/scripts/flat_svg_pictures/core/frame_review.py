"""Pure, hash-bound review record. A human verdict is never inferred from lint."""

import re
from dataclasses import dataclass
from typing import Dict, Mapping, Tuple

from . import digest, json_object
from .errors import Refused

RECORD = 'review.json'
ARTIFACTS = ('frame.svg', 'preview.png', 'thumbnail.png')
DRAFT, APPROVED, REJECTED, STALE = 'draft', 'approved', 'rejected', 'stale'
_FIELDS = {'schema_version', 'status', 'reviewer', 'note', 'sha256'}
_SHA = re.compile(r'[0-9a-f]{64}')
_PNG_HEAD = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'


@dataclass(frozen=True)
class Review:
    status: str
    reviewer: str
    note: str
    sha256: Dict[str, str]


@dataclass(frozen=True)
class Verdict:
    status: str
    changed: Tuple[str, ...] = ()


def draft(art: Mapping[str, bytes]) -> Review:
    return Review(DRAFT, '', '', fingerprints(art))


def read(text: str) -> Review:
    raw = json_object.read(text, 'frame review')
    if set(raw) != _FIELDS or type(raw['schema_version']) is not int or raw['schema_version'] != 1:
        raise Refused('frame review fields or schema version do not match review v1')
    status, reviewer, note, hashes = (raw[name] for name in ('status', 'reviewer', 'note', 'sha256'))
    if status not in (DRAFT, APPROVED, REJECTED) or not isinstance(reviewer, str) or not isinstance(note, str):
        raise Refused('review must have draft, approved or rejected status and text reviewer and note')
    if status != DRAFT and (not reviewer.strip() or not note.strip()):
        raise Refused('a decision needs a reviewer and a review note')
    if not isinstance(hashes, dict) or set(hashes) != set(ARTIFACTS):
        raise Refused('review must fingerprint exactly: {}'.format(', '.join(ARTIFACTS)))
    if not all(isinstance(value, str) and _SHA.fullmatch(value) for value in hashes.values()):
        raise Refused('review needs lowercase SHA-256 fingerprints')
    return Review(status, reviewer, note, hashes)


def verify(review: Review, art: Mapping[str, bytes]) -> Verdict:
    current = fingerprints(art)
    changed = tuple(name for name in ARTIFACTS if current[name] != review.sha256[name])
    return Verdict(STALE, changed) if changed else Verdict(review.status)


def fingerprints(art: Mapping[str, bytes]) -> Dict[str, str]:
    if set(art) != set(ARTIFACTS) or not all(art.values()):
        raise Refused('review folder needs non-empty {}'.format(', '.join(ARTIFACTS)))
    _png_header(art['preview.png'], 'preview.png')
    if _png_header(art['thumbnail.png'], 'thumbnail.png')[0] != 375:
        raise Refused('thumbnail.png must be 375 pixels wide')
    return {name: digest.sha256(art[name]) for name in ARTIFACTS}


def _png_header(data: bytes, name: str) -> Tuple[int, int]:
    if len(data) < 33 or not data.startswith(_PNG_HEAD):
        raise Refused('{} needs a PNG header'.format(name))
    width = int.from_bytes(data[16:20], 'big')
    height = int.from_bytes(data[20:24], 'big')
    if not width or not height:
        raise Refused('{} needs non-zero dimensions'.format(name))
    return width, height
