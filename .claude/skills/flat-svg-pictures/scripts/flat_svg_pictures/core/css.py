"""Just enough CSS reading to judge the motion in an SVG <style> block: rules, @keyframes and animations. Pure."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, Iterator, List, Optional, Tuple

COMMENT = re.compile(r'/\*.*?\*/', re.S)
TIME = re.compile(r'^(-?[\d.]+)(ms|s)$')
TIMING_WORDS = {'linear', 'ease', 'ease-in', 'ease-out', 'ease-in-out', 'step-start', 'step-end'}
OTHER_WORDS = {'infinite', 'normal', 'reverse', 'alternate', 'alternate-reverse', 'none', 'forwards', 'backwards',
               'both', 'running', 'paused'}
REDUCED_MOTION = re.compile(r'@media[^{]*prefers-reduced-motion\s*:\s*reduce', re.I)
CLASS = re.compile(r'\.([A-Za-z_][\w-]*)')


@dataclass(frozen=True)
class Stop:
    at: float  # percent, 0 to 100
    declarations: str


@dataclass(frozen=True)
class Animation:
    selector: str
    classes: Tuple[str, ...]  # the classes the selector's last compound names
    name: str
    duration: float  # seconds
    timing: str
    alternate: bool
    timed: bool = True  # False when the rule declares no duration: duration 0.0 then means "not declared"


def strip_comments(text: str) -> str:
    return COMMENT.sub('', text)


def blocks(text: str) -> Iterator[Tuple[str, str]]:
    """(prelude, body) of every top-level block in text; the body keeps its nested blocks."""
    depth, start, prelude_start = 0, 0, 0
    for index, char in enumerate(text):
        if char == '{':
            if depth == 0:
                start = index
            depth += 1
        elif char == '}' and depth:
            depth -= 1
            if depth == 0:
                yield text[prelude_start:start].strip().split(';')[-1].strip(), text[start + 1:index]
                prelude_start = index + 1


def keyframes(text: str) -> Dict[str, List[Stop]]:
    """Every @keyframes block by name, its stops sorted by position (from = 0, to = 100)."""
    found: Dict[str, List[Stop]] = {}
    for prelude, body in _all_blocks(strip_comments(text)):
        if prelude.lower().startswith(('@keyframes', '@-webkit-keyframes')):
            name = prelude.split(None, 1)[1].strip() if len(prelude.split()) > 1 else ''
            stops = [Stop(_percent(part), ' '.join(inner.split()).strip().rstrip(';').strip())
                     for selector, inner in blocks(body) for part in selector.split(',')]
            found[name] = sorted(stops, key=lambda stop: stop.at)
    return found


def _percent(text: str) -> float:
    word = text.strip().lower()
    if word == 'from':
        return 0.0
    if word == 'to':
        return 100.0
    try:
        return float(word.rstrip('%'))
    except ValueError:
        return -1.0


def _all_blocks(text: str) -> Iterator[Tuple[str, str]]:
    """Top-level blocks and the blocks inside @media and @supports."""
    for prelude, body in blocks(text):
        if prelude.lower().startswith(('@media', '@supports')):
            yield from blocks(body)
        else:
            yield prelude, body


def has_reduced_motion(text: str) -> bool:
    """Whether a @media (prefers-reduced-motion: reduce) block switches animations off."""
    for prelude, body in blocks(strip_comments(text)):
        if REDUCED_MOTION.match(prelude) and 'animation' in body:
            return True
    return False


def animations(text: str) -> List[Animation]:
    """Each animation a rule starts (outside the reduced-motion block), from the shorthand or the longhands."""
    found: List[Animation] = []
    for prelude, body in blocks(strip_comments(text)):
        if REDUCED_MOTION.match(prelude) or prelude.startswith('@keyframes') or prelude.startswith('@-webkit'):
            continue
        inner = blocks(body) if prelude.startswith('@') else [(prelude, body)]
        for selector, declarations in inner:
            found += _rule_animations(selector, _declarations(declarations))
    return found


def _declarations(body: str) -> Dict[str, str]:
    pairs = (part.split(':', 1) for part in body.split(';') if ':' in part)
    return {name.strip().lower(): value.replace('!important', '').strip() for name, value in pairs}


def _rule_animations(selector: str, declarations: Dict[str, str]) -> List[Animation]:
    found = []
    for part in split_top(declarations.get('animation', ''), ','):
        parsed = _shorthand(part)
        if parsed:
            found.append(_animation(selector, *parsed))
    names = [name.strip() for name in declarations.get('animation-name', '').split(',') if name.strip()]
    for name in names:
        if name != 'none':
            declared = _seconds(declarations.get('animation-duration', '').split(',')[0].strip())
            timing = declarations.get('animation-timing-function', 'ease').split(',')[0].strip()
            alternate = 'alternate' in declarations.get('animation-direction', '')
            found.append(_animation(selector, name, declared, timing, alternate))
    return found


def _animation(selector: str, name: str, duration: Optional[float], timing: str, alternate: bool) -> Animation:
    last = selector.split(',')
    classes = tuple(sorted({cls for compound in last for cls in CLASS.findall(compound.split()[-1] if
                                                                              compound.split() else '')}))
    return Animation(selector.strip(), classes, name, duration or 0.0, timing, alternate, duration is not None)


def _shorthand(text: str) -> Optional[Tuple[str, Optional[float], str, bool]]:
    """(name, duration, timing, alternate) of one animation shorthand, or None for `none`; duration None when the
    shorthand names no time."""
    name, timing, alternate, times = '', 'ease', False, []
    for word in split_top(text, ' '):
        lowered = word.lower()
        seconds = _seconds(lowered)
        if seconds is not None:
            times.append(seconds)
        elif lowered in TIMING_WORDS or lowered.startswith(('cubic-bezier(', 'steps(')):
            timing = lowered
        elif lowered.startswith('alternate'):
            alternate = True
        elif lowered not in OTHER_WORDS and not lowered.replace('.', '').isdigit():
            name = word
    return (name, times[0] if times else None, timing, alternate) if name else None


def _seconds(word: str) -> Optional[float]:
    match = TIME.match(word.strip())
    if not match:
        return None
    value = float(match.group(1))
    return value / 1000 if match.group(2) == 'ms' else value


def split_top(text: str, separator: str) -> List[str]:
    """text split at separator outside parentheses, empty parts dropped (' ' splits on any whitespace)."""
    parts, depth, current = [], 0, ''
    for char in text:
        depth += (char == '(') - (char == ')')
        boundary = char.isspace() if separator == ' ' else char == separator
        if boundary and depth == 0:
            parts.append(current)
            current = ''
        else:
            current += char
    parts.append(current)
    return [part.strip() for part in parts if part.strip()]


def classes_in(selector: str) -> List[str]:
    return CLASS.findall(selector)
