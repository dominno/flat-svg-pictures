"""Health rules for `doctor`: turn observed facts into ok/warn/fail checks. Pure: the facts come from a port."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

OK, WARN, FAIL = 'ok', 'warn', 'fail'


@dataclass(frozen=True)
class Facts:
    python: Tuple[int, int, int]
    platform: str
    tools: Dict[str, Optional[str]]  # program name -> its path on PATH, or None
    versions: Mapping[str, Optional[Tuple[int, ...]]] = field(default_factory=dict)  # name -> version it reports


@dataclass(frozen=True)
class Check:
    status: str
    name: str
    detail: str


def evaluate(facts: Facts, min_python: Tuple[int, ...], required: Sequence[str], optional: Sequence[str],
             min_versions: Optional[Mapping[str, Tuple[int, ...]]] = None) -> List[Check]:
    """One check for Python, then one per required program (fail when missing or older than its minimum
    version) and optional program (warn)."""
    status = OK if tuple(facts.python) >= tuple(min_python) else FAIL
    checks = [Check(status, 'python', '{} on {} (needs {}+)'.format(_dotted(facts.python), facts.platform,
                                                                     _dotted(min_python)))]
    minimum = min_versions or {}
    checks += [_tool(name, facts, minimum.get(name), FAIL) for name in required]
    checks += [_tool(name, facts, minimum.get(name), WARN) for name in optional]
    return checks


def healthy(checks: Sequence[Check]) -> bool:
    return all(check.status != FAIL for check in checks)


def _tool(name: str, facts: Facts, minimum: Optional[Tuple[int, ...]], missing: str) -> Check:
    path, version = facts.tools.get(name), facts.versions.get(name)
    if not path:
        return Check(missing, name, 'not found on PATH')
    if minimum is None:
        return Check(OK, name, path)
    if version is None:
        return Check(WARN, name, '{}: cannot tell its version (needs {}+)'.format(path, _dotted(minimum)))
    if tuple(version) < tuple(minimum):
        return Check(missing, name, '{} is {}; needs {}+'.format(path, _dotted(version), _dotted(minimum)))
    return Check(OK, name, '{} ({})'.format(path, _dotted(version)))


def _dotted(version: Sequence[int]) -> str:
    return '.'.join(str(part) for part in version)


def optional(name: str, missing: str, ready: str) -> Check:
    """A check for an optional extra: warn with what is missing, or ok."""
    return Check(WARN, name, missing) if missing else Check(OK, name, ready)
