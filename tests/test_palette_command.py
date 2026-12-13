"""palette: material base pairs, touching tone pairs and sign hues of a token file, by CIE76 Delta E."""
import json

import pytest

from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core import palette
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.look import delta_e
from helpers import TOKENS

# Two dark greys a few Delta E apart (the old slate-shade and rubber), far from the one sign.
NEAR = (':root { --slate: #4a5568; --slate-shade: #343c4b; --slate-light: #6d788c;'
        ' --rubber: #2f3440; --rubber-shade: #1f232b; --rubber-light: #4a505e;'
        ' --sign-prohibit: #d64545; --sign-ink: #ffffff; --shadow: #1d243029; }')
CLEAN = (':root { --wood: #c99a62; --wood-shade: #a67a45; --wood-light: #e3bf8f;'
         ' --teal: #3fa7a3; --teal-shade: #2b8581; --teal-light: #79cbc7;'
         ' --sign-prohibit: #d64545; --sign-ink: #ffffff; }')


def write(tmp_path, text, name='tokens.css'):
    path = tmp_path / name
    path.write_text(text)
    return str(path)


def test_near_materials_are_listed_by_kind_and_fail(tmp_path, capsys):
    assert main(['palette', write(tmp_path, NEAR)]) == 1
    out = capsys.readouterr().out
    assert 'material rubber slate = 14.8 (min 20; #2f3440 #4a5568)' in out
    assert 'tone rubber slate-shade = 4.04 (min 8;' in out
    assert 'tone rubber-light slate = 3.92 (min 8;' in out
    assert out.rstrip().endswith('palette: failed')


def test_clean_palette_passes(tmp_path, capsys):
    assert main(['palette', write(tmp_path, CLEAN)]) == 0
    assert capsys.readouterr().out.rstrip().endswith('palette: passed')


def test_json_shape(tmp_path, capsys):
    assert main(['palette', write(tmp_path, NEAR), '--json']) == 1
    report = json.loads(capsys.readouterr().out)
    assert set(report) == {'ok', 'minimum', 'tone_minimum', 'sign_minimum', 'materials', 'signs', 'pairs'}
    assert report['ok'] is False and report['minimum'] == 20 and report['tone_minimum'] == 8
    assert report['materials'] == ['rubber', 'slate'] and report['signs'] == ['sign-prohibit']
    for pair in report['pairs']:
        assert set(pair) == {'kind', 'first', 'second', 'first_value', 'second_value', 'delta_e', 'minimum'}
    bases = [pair for pair in report['pairs'] if pair['kind'] == 'material']
    assert [(pair['first'], pair['second'], pair['minimum']) for pair in bases] == [('rubber', 'slate', 20)]
    assert bases[0]['delta_e'] == round(delta_e('#2f3440', '#4a5568'), 2)
    assert bases[0]['first_value'] == '#2f3440'
    assert [pair['delta_e'] for pair in report['pairs']] == sorted(pair['delta_e'] for pair in report['pairs'])


def test_min_option_moves_the_material_threshold_only(tmp_path, capsys):
    path = write(tmp_path, CLEAN)
    assert main(['palette', path, '--min', '100', '--json']) == 1
    report = json.loads(capsys.readouterr().out)
    assert {pair['kind'] for pair in report['pairs']} == {'material'}
    assert main(['palette', path, '--min', '0']) == 4


def test_sign_hue_near_a_material_base_is_listed(tmp_path, capsys):
    text = CLEAN.replace('--teal: #3fa7a3', '--teal: #d04848')
    assert main(['palette', write(tmp_path, text), '--json']) == 1
    pairs = json.loads(capsys.readouterr().out)['pairs']
    assert any(p['kind'] == 'sign' and (p['first'], p['second']) == ('sign-prohibit', 'teal') for p in pairs)


def test_sign_ink_and_translucent_tokens_are_not_compared():
    report = palette.check({'wood': '#c99a62', 'wood-shade': '#a67a45', 'wood-light': '#e3bf8f',
                            'sign-ink': '#c99a62', 'sign-veil': '#c99a6280'})
    assert report.ok and report.signs == ()


def test_refused_inputs(tmp_path):
    with pytest.raises(Refused):
        palette.check({'wood': '#c99a62', 'sign-safe': '#2e9e5b'})  # no material with both tones
    with pytest.raises(Refused):
        palette.check({'wood': '#c99a62', 'wood-shade': '#a67a45', 'wood-light': '#e3bf8f'}, minimum=-1)
    assert main(['palette', write(tmp_path, ':root { --sign-safe: #2e9e5b; }')]) == 4


def test_default_tokens_list_only_the_documented_exceptions():
    """references/style.md (Tokens) justifies these two; any other pair is a palette regression."""
    report = palette.check(_tokens())
    assert {(p.kind, p.first, p.second) for p in report.pairs} == {
        ('tone', 'paper-shade', 'steel-light'), ('sign', 'sign-unknown', 'steel')}


def _tokens():
    from flat_svg_pictures.core.colors import parse_tokens
    with open(TOKENS, encoding='utf-8') as handle:
        return parse_tokens(handle.read(), 'css')
