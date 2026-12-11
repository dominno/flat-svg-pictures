"""Shared test data: the bundled starter palette and small pictures."""
from conftest import SKILL

TOKENS = str(SKILL / 'assets' / 'tokens.css')
REDUCED = '@media (prefers-reduced-motion: reduce) { * { animation: none !important } }'


def view(body, width=600, height=200, style=''):
    css = '<style>{}</style>'.format(style) if style else ''
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="{0}" height="{1}" viewBox="0 0 {0} {1}" role="img" '
            'data-view="test"><title>t</title>{2}{3}</svg>'.format(width, height, css, body))


def public_styles():
    """Slugs of the installed public style packs, read from the skill's styles folder (test fixtures excluded)."""
    import os
    folder = os.path.join(os.path.dirname(__file__), '..', '.claude', 'skills', 'flat-svg-pictures', 'styles')
    return sorted(name for name in os.listdir(folder)
                  if not name.startswith('_') and os.path.isfile(os.path.join(folder, name, 'pack.json')))
