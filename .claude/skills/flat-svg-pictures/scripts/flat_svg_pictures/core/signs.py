"""The five sign glyphs a state can show, drawn in a 16 px box from the sign tokens (sign-<kind> and sign-ink).
Simple geometry of the project's own; strokes are allowed inside a sign group only, and every stroked path says
fill="none" (an SVG path without a fill is filled black). Pure."""
from __future__ import annotations

from typing import List, Mapping

from .errors import Refused

GLYPHS = {
    'prohibit': ('<circle cx="8" cy="8" r="8" fill="{kind}"/><circle cx="8" cy="8" r="5.2" fill="{ink}"/>'
                 '<path d="M4.4 4.4 L11.6 11.6" stroke="{kind}" stroke-width="2.4" stroke-linecap="round" fill="none"/>'),
    'warning': ('<path d="M8 0.5 L15.6 15 L0.4 15 Z" fill="{kind}"/>'
                '<path d="M8 5.5 L8 10" stroke="{ink}" stroke-width="2" stroke-linecap="round" fill="none"/>'
                '<circle cx="8" cy="12.6" r="1.1" fill="{ink}"/>'),
    'safe': ('<circle cx="8" cy="8" r="8" fill="{kind}"/>'
             '<path d="M4.4 8.4 L7 11 L11.8 5.6" stroke="{ink}" stroke-width="2" stroke-linecap="round" '
             'stroke-linejoin="round" fill="none"/>'),
    'info': ('<circle cx="8" cy="8" r="8" fill="{kind}"/><circle cx="8" cy="4.6" r="1.3" fill="{ink}"/>'
             '<path d="M8 7.6 L8 12" stroke="{ink}" stroke-width="2.2" stroke-linecap="round" fill="none"/>'),
    'unknown': ('<circle cx="8" cy="8" r="8" fill="{kind}"/>'
                '<path d="M5.6 6.2 C5.6 3.4 10.4 3.4 10.4 6.2 C10.4 8 8 8.2 8 9.8" stroke="{ink}" stroke-width="2" '
                'stroke-linecap="round" fill="none"/><circle cx="8" cy="12.6" r="1.2" fill="{ink}"/>'),
}


def draw(kind: str, x: float, y: float, tokens: Mapping[str, str]) -> List[str]:
    """The lines of a <g class="sign"> showing `kind` with its top-left corner at (x, y)."""
    if kind not in GLYPHS:
        raise Refused('no sign {!r}; signs are {}'.format(kind, ', '.join(sorted(GLYPHS))))
    missing = [name for name in ('sign-' + kind, 'sign-ink') if name not in tokens]
    if missing:
        raise Refused('the tokens need {} to draw the {} sign'.format(' and '.join(missing), kind))
    glyph = GLYPHS[kind].format(kind=tokens['sign-' + kind], ink=tokens['sign-ink'])
    return ['  <g class="sign" data-sign="{}" transform="translate({:g} {:g})">'.format(kind, x, y),
            '    ' + glyph, '  </g>']
