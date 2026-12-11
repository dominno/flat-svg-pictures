"""Use case: measured look over one SVG or a folder, with optional timeline evidence."""
from __future__ import annotations

import json
import posixpath
from dataclasses import asdict
from typing import Optional
from ..core import look, timeline
from ..core.errors import Failed, Refused
from ..port import files, tokens
from . import stylepacks


def run(target: str, tokens_path: str, style: str = 'flat', spec_path: Optional[str] = None) -> dict:
    store = files.use()
    pack = stylepacks.load(style)
    palette = tokens.use().load(tokens_path)
    plan = _plan(spec_path)
    paths = ([posixpath.join(target, path) for path in store.list_files(target, ('*.svg',))]
             if store.is_folder(target) else [target])
    if not paths:
        raise Failed('no .svg file under {}: look not run'.format(target))
    results = {}
    for path in paths:
        try:
            result = look.measure(store.read_text(path), palette, pack, plan)
            results[path] = dict(asdict(result), ok=result.ok)
        except Refused as problem:
            results[path] = {'ok': False, 'problems': [str(problem)], 'measures': []}
    return {'ok': all(result['ok'] for result in results.values()), 'style': style, 'files': results}


def _plan(path: Optional[str]) -> Optional[timeline.TimelinePlan]:
    if path is None:
        return None
    try:
        spec = json.loads(files.use().read_text(path))
    except ValueError as problem:
        raise Refused('timeline is not JSON: {}'.format(problem))
    if not isinstance(spec, dict):
        raise Refused('timeline needs one JSON object')
    return timeline.plan(spec)
