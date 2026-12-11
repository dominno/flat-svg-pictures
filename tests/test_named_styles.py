"""Public proof pictures and their second subjects meet their own profiles, not default flat."""
import pytest

from conftest import ROOT, SKILL
from flat_svg_pictures.app import stylepacks
from flat_svg_pictures.core import colors, lint, look


@pytest.mark.parametrize('slug', ['iso-diorama', 'pictogram', 'paper-cut', 'silkscreen',
                                 'assembly-line', 'line-cutaway', 'transit-map'])
@pytest.mark.parametrize('folder', ['', 'sketches'])
def test_proof_and_second_subject_meet_selected_profile(slug, folder):
    pack = stylepacks.load(slug)
    tokens = colors.parse_tokens((SKILL / 'styles' / slug / 'tokens.css').read_text(), 'css')
    path = ROOT / 'examples/styles' / folder / (slug + '.svg')
    text = path.read_text()
    assert lint.check_files({path.name: text}, tokens, pack) == []
    result = look.measure(text, tokens, pack)
    assert result.ok, result
