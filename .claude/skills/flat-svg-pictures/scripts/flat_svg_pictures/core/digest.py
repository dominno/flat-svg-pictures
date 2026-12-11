"""digest: a sha256 manifest of generated pictures and the inputs they were made from, and the comparison that
says whether they are CURRENT, STALE (an input changed: render again), CHANGED (an output differs from the record)
or MISSING. Pure: the bytes and the timestamp are passed in."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Dict, List, Mapping, Optional

from .errors import Refused

CURRENT, STALE, CHANGED, MISSING = 'CURRENT', 'STALE', 'CHANGED', 'MISSING'


@dataclass(frozen=True)
class DigestReport:
    status: str
    stale_inputs: List[str] = field(default_factory=list)
    changed: List[str] = field(default_factory=list)
    missing: List[str] = field(default_factory=list)
    unlisted: List[str] = field(default_factory=list)
    look: Optional[dict] = None


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build(files: Mapping[str, bytes], inputs: Mapping[str, bytes], generated: str, look: Optional[dict] = None) -> dict:
    """The manifest: each file's sha256 and size, each input's sha256, and when it was recorded."""
    result = {'generated': generated,
            'files': {path: {'sha256': sha256(data), 'bytes': len(data)} for path, data in sorted(files.items())},
            'inputs': {path: sha256(data) for path, data in sorted(inputs.items())}}
    if look is not None:
        result['look'] = look
    return result


def read(text: str) -> dict:
    try:
        manifest = json.loads(text)
    except ValueError as problem:
        raise Refused('the manifest is not JSON: {}; record it again with --write'.format(problem))
    if not (isinstance(manifest, dict) and isinstance(manifest.get('files'), dict)
            and isinstance(manifest.get('inputs', {}), dict)):
        raise Refused('the manifest needs "files" and "inputs" objects; record it again with --write')
    measured = manifest.get('look')
    if measured is not None and not (isinstance(measured, dict) and type(measured.get('ok')) is bool
                                     and isinstance(measured.get('files'), dict)):
        raise Refused('the manifest look needs ok and files; record it again with --write')
    return manifest


def compare(manifest: dict, files: Mapping[str, bytes], inputs: Mapping[str, bytes]) -> DigestReport:
    """files: the outputs found now; inputs: the bytes of every input the manifest lists (a missing one absent)."""
    recorded: Dict[str, dict] = manifest['files']
    missing = sorted(path for path in recorded if path not in files)
    missing += sorted(path for path in manifest.get('inputs', {}) if path not in inputs)
    changed = sorted(path for path, data in files.items()
                     if path in recorded and recorded[path].get('sha256') != sha256(data))
    unlisted = sorted(path for path in files if path not in recorded)
    stale = sorted(path for path, digest in manifest.get('inputs', {}).items()
                   if path in inputs and sha256(inputs[path]) != digest)
    status = MISSING if missing else STALE if stale else CHANGED if changed or unlisted else CURRENT
    return DigestReport(status, stale, changed, missing, unlisted, manifest.get('look'))
