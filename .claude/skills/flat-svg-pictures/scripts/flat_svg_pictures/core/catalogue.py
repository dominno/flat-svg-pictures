"""The starter catalogue: group shipped object files into entries, pick objects by name, and recolour a drawing by
token name (each literal colour -> the default token whose value it is -> that token's value in a project palette).
Pure: texts and palettes are passed in."""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass
from typing import Dict, Iterator, List, Mapping, Sequence, Set, Tuple

from . import colors, config, svg
from .errors import Refused

# A colour literal: not part of a name or an entity (&#123;) and not an id reference (url(#a1)).
LITERAL = re.compile(r'(?<![\w&(])#[0-9a-fA-F]{3,8}\b')
GROUP = re.compile(r'<(/?)g\b([^>]*?)(/?)>')
SIGN_CLASS = re.compile(r'\bclass\s*=\s*["\'](?:[^"\']*\s)?' + re.escape(config.SIGN) + r'(?:\s[^"\']*)?["\']')
SIGN_PREFIX = 'sign-'
STATE_SEPARATOR = '--'


@dataclass(frozen=True)
class Entry:
    name: str
    title: str
    desc: str
    canvas: Tuple[int, int, int, int]  # width, height, floor line y, origin x
    states: Tuple[str, ...]  # the base file's state first, then the state files' in name order
    files: Tuple[str, ...]  # the base file first


def object_of(path: str) -> str:
    """The object name of a catalogue file name: lamp.svg and lamp--blocked.svg are both lamp."""
    stem = path.rsplit('/', 1)[-1][:-len('.svg')]
    return stem.split(STATE_SEPARATOR, 1)[0]


def entries(texts: Mapping[str, str]) -> List[Entry]:
    """One entry per object with a base file, by name; texts maps file names to SVG text."""
    found = []
    for base in sorted(path for path in texts if STATE_SEPARATOR not in path):
        name = object_of(base)
        root = svg.parse(texts[base])
        others = sorted(path for path in texts if path != base and object_of(path) == name)
        states = [root.attrs.get('data-state', 'idle')]
        states += [svg.parse(texts[path]).attrs.get('data-state', '') for path in others]
        canvas = tuple(int(svg.number(root.attrs.get(key))) for key in ('width', 'height', 'data-floor',
                                                                        'data-origin'))
        found.append(Entry(name, svg.text_of(root, 'title'), svg.text_of(root, 'desc'),
                           (canvas[0], canvas[1], canvas[2], canvas[3]), tuple(states), tuple([base] + others)))
    return found


def select(wanted: Sequence[str], known: Sequence[str]) -> List[str]:
    """The wanted names in order, without repeats; Refused naming each unknown one with its close names."""
    unknown = [name for name in wanted if name not in known]
    if unknown:
        raise Refused('; '.join('no object {!r} in the starter catalogue{}'.format(name, _close(name, known))
                                for name in unknown) + ' (fsp catalogue list shows them all)')
    return list(dict.fromkeys(wanted))


def _close(name: str, known: Sequence[str]) -> str:
    close = difflib.get_close_matches(name, known, n=3, cutoff=0.5)
    return ' (close: {})'.format(', '.join(close)) if close else ''


def reverse_map(tokens: Mapping[str, str]) -> Dict[str, Tuple[str, ...]]:
    """Every token value -> the names that hold it, sorted."""
    names: Dict[str, List[str]] = {}
    for name, value in tokens.items():
        names.setdefault(value, []).append(name)
    return {value: tuple(sorted(held)) for value, held in names.items()}


def recolour(texts: Mapping[str, str], default: Mapping[str, str], project: Mapping[str, str]) -> Dict[str, str]:
    """Each text with every colour literal swapped for the project's value of the default token it stands for.
    A value two default tokens share is settled by where it is drawn: inside a sign group by the sign- token, outside
    by the other. Refused, listing every case, when a literal is no default token's value, still matches several
    tokens, or names a token the project lacks; nothing is returned half done."""
    reverse = reverse_map(default)
    named = {path: list(_named_literals(text, reverse)) for path, text in texts.items()}
    unmapped: Set[str] = set()
    ambiguous: Dict[str, Tuple[str, ...]] = {}
    for found in named.values():
        for _, value, names in found:
            if not names:
                unmapped.add(value)
            elif len(names) > 1:
                ambiguous[value] = names
    missing = sorted({names[0] for found in named.values() for _, _, names in found
                      if len(names) == 1 and names[0] not in project})
    _refuse_unless_clean(sorted(unmapped), ambiguous, missing)
    return {path: _swap(texts[path], [(span, project[names[0]]) for span, _, names in named[path]])
            for path in texts}


def _named_literals(text: str, reverse: Mapping[str, Tuple[str, ...]]
                    ) -> Iterator[Tuple[Tuple[int, int], str, Tuple[str, ...]]]:
    signs = _sign_spans(text)
    for match in LITERAL.finditer(text):
        value = colors.normalize(match.group(0))
        if value is None:
            continue
        names = reverse.get(value, ())
        if len(names) > 1:
            in_sign = any(start <= match.start() < end for start, end in signs)
            settled = tuple(name for name in names if name.startswith(SIGN_PREFIX) == in_sign)
            names = settled or names
        yield match.span(), value, names


def _sign_spans(text: str) -> List[Tuple[int, int]]:
    """(start, end) of each <g class="sign"> group, nested groups inside it included."""
    spans: List[Tuple[int, int]] = []
    stack: List[Tuple[int, bool]] = []
    for match in GROUP.finditer(text):
        closing, attrs, empty = match.groups()
        if closing:
            if stack:
                start, is_sign = stack.pop()
                if is_sign:
                    spans.append((start, match.end()))
        elif not empty:
            stack.append((match.start(), bool(SIGN_CLASS.search(attrs))))
    return spans


def _refuse_unless_clean(unmapped: List[str], ambiguous: Mapping[str, Tuple[str, ...]], missing: List[str]) -> None:
    problems = []
    if unmapped:
        problems.append('colours that are no default token\'s value: {}'.format(', '.join(unmapped)))
    if ambiguous:
        problems.append('colours that several default tokens share: {}'.format('; '.join(
            '{} ({})'.format(value, ', '.join(names)) for value, names in sorted(ambiguous.items()))))
    if missing:
        problems.append('the project tokens file lacks {}: add them'.format(', '.join(missing)))
    if problems:
        raise Refused('cannot recolour by token name: ' + '; '.join(problems))


def _swap(text: str, changes: Sequence[Tuple[Tuple[int, int], str]]) -> str:
    parts, last = [], 0
    for (start, end), value in changes:
        parts += [text[last:start], value]
        last = end
    return ''.join(parts) + text[last:]
