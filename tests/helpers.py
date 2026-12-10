"""Shared test data: the bundled starter palette and small pictures."""
from conftest import SKILL

TOKENS = str(SKILL / 'assets' / 'tokens.css')
REDUCED = '@media (prefers-reduced-motion: reduce) { * { animation: none !important } }'


def view(body, width=600, height=200, style=''):
    css = '<style>{}</style>'.format(style) if style else ''
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="{0}" height="{1}" viewBox="0 0 {0} {1}" role="img" '
            'data-view="test"><title>t</title>{2}{3}</svg>'.format(width, height, css, body))
