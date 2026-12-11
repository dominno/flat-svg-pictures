"""Use case: digest. Record (--write) or check the sha256 manifest of a folder of generated pictures and the inputs
they were made from. The clock stamps only the manifest."""
from __future__ import annotations

import json
import posixpath
from typing import Dict, List, Optional, Sequence

from ..core import digest as manifest_rules
from ..core.errors import Failed, Refused
from ..port import clock, files
from . import look, stylepacks

PATTERNS = ('*.svg', '*.html', '*.css', '*.png')


def run(folder: str, inputs: Sequence[str], write: bool, manifest_name: str,
        tokens_path: Optional[str] = None, style: str = 'flat',
        spec_path: Optional[str] = None) -> manifest_rules.DigestReport:
    """inputs: paths relative to folder (only with write; a check reads them from the manifest)."""
    if tokens_path and not write:
        raise Refused('digest --tokens measures only with --write; checking uses the recorded measures')
    if spec_path and not tokens_path:
        raise Refused('digest --timeline needs --tokens')
    store = files.use()
    manifest_path = posixpath.join(folder, manifest_name)
    outputs = {path: store.read_bytes(posixpath.join(folder, path))
               for path in store.list_files(folder, PATTERNS) if path != manifest_name}
    if write:
        measured = look.run(folder, tokens_path, style, spec_path) if tokens_path else None
        dependencies = list(inputs)
        if tokens_path:
            dependencies += [tokens_path, posixpath.join(stylepacks.STYLES, style, 'pack.json')]
            if spec_path:
                dependencies.append(spec_path)
        recorded = manifest_rules.build(outputs, _read(folder, dependencies, strict=True), clock.use().now(),
                                        measured)
        store.write_text(manifest_path, json.dumps(recorded, indent=2, sort_keys=True) + '\n')
        return manifest_rules.DigestReport(manifest_rules.CURRENT, look=measured)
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
