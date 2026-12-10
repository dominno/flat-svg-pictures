"""Use case: digest. Record (--write) or check the sha256 manifest of a folder of generated pictures and the inputs
they were made from. The clock stamps only the manifest."""
from __future__ import annotations

import json
import posixpath
from typing import Dict, List, Sequence

from ..core import digest as manifest_rules
from ..core.errors import Failed
from ..port import clock, files

PATTERNS = ('*.svg', '*.html', '*.css')


def run(folder: str, inputs: Sequence[str], write: bool, manifest_name: str) -> manifest_rules.DigestReport:
    """inputs: paths relative to folder (only with write; a check reads them from the manifest)."""
    store = files.use()
    manifest_path = posixpath.join(folder, manifest_name)
    outputs = {path: store.read_bytes(posixpath.join(folder, path))
               for path in store.list_files(folder, PATTERNS) if path != manifest_name}
    if write:
        recorded = manifest_rules.build(outputs, _read(folder, inputs, strict=True), clock.use().now())
        store.write_text(manifest_path, json.dumps(recorded, indent=2, sort_keys=True) + '\n')
        return manifest_rules.DigestReport(manifest_rules.CURRENT)
    if not store.exists(manifest_path):
        raise Failed('no manifest {}: record one with --write'.format(manifest_path))
    recorded = manifest_rules.read(store.read_text(manifest_path))
    return manifest_rules.compare(recorded, outputs, _read(folder, list(recorded.get('inputs', {})), strict=False))


def _read(folder: str, inputs: Sequence[str], strict: bool) -> Dict[str, bytes]:
    found: Dict[str, bytes] = {}
    missing: List[str] = []
    for path in inputs:
        full = posixpath.normpath(posixpath.join(folder, path))
        if files.use().exists(full):
            found[path] = files.use().read_bytes(full)
        else:
            missing.append(path)
    if strict and missing:
        raise Failed('input not found: {}'.format(', '.join(missing)))
    return found
