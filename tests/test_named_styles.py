"""Public proof pictures and their second subjects meet their own profiles, not default flat."""
import json

import pytest

from conftest import ROOT, SKILL
from flat_svg_pictures.app import stylepacks
from flat_svg_pictures.core import colors, lint, look, timeline


@pytest.mark.parametrize('slug', ['iso-diorama', 'pictogram', 'paper-cut', 'silkscreen',
                                 'assembly-line', 'line-cutaway', 'transit-map',
                                 'toy-tycoon', 'sticker', 'ui-glyph'])
@pytest.mark.parametrize('folder', ['', 'sketches'])
def test_proof_and_second_subject_meet_selected_profile(slug, folder):
    pack = stylepacks.load(slug)
    tokens = colors.parse_tokens((SKILL / 'styles' / slug / 'tokens.css').read_text(), 'css')
    path = ROOT / 'examples/styles' / folder / (slug + '.svg')
    text = path.read_text()
    assert lint.check_files({path.name: text}, tokens, pack) == []
    spec = path.with_suffix('.timeline.json')
    plan = timeline.plan(json.loads(spec.read_text())) if spec.exists() else None
    result = look.measure(text, tokens, pack, plan)
    assert result.ok, result
