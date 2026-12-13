"""new-object: scaffold one catalogue object (base file with the states table, or one state file)."""
import json
import re

import pytest

from conftest import ROOT
from flat_svg_pictures.app import look, new_object
from flat_svg_pictures.core import signs, svg
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core.errors import Refused
from helpers import TOKENS


def test_the_use_case_writes_the_base_file_then_a_state_file_on_its_canvas(tmp_path):
    base = new_object.run('cargo-box', str(tmp_path), 'A box of cargo.', 'idle', (120, 100), None, None, 'wood',
                          TOKENS)
    assert base.path == str(tmp_path / 'cargo-box.svg') and base.canvas == (120, 100, 92, 60)
    blocked = new_object.run('cargo-box', str(tmp_path), 'A box of cargo.', 'blocked', None, None, None, 'wood',
                             TOKENS)
    text = (tmp_path / 'cargo-box--blocked.svg').read_text(encoding='utf-8')
    assert blocked.canvas == base.canvas and 'data-sign="prohibit"' in text and 'width="120"' in text


def test_the_use_case_refuses_an_existing_file_a_missing_base_and_an_unknown_state(tmp_path):
    new_object.run('lamp', str(tmp_path), 'A lamp.', 'idle', None, None, None, None, TOKENS)
    with pytest.raises(Refused, match='exists'):
        new_object.run('lamp', str(tmp_path), 'A lamp.', 'idle', None, None, None, None, TOKENS)
    with pytest.raises(Refused, match='states table'):
        new_object.run('lamp', str(tmp_path), 'A lamp.', 'melting', None, None, None, None, TOKENS)
    with pytest.raises(Refused, match='base'):
        new_object.run('gear', str(tmp_path), 'A gear.', 'working', None, None, None, None, TOKENS)


def test_the_command_prints_json_and_the_file_passes_lint(tmp_path, capsys):
    assert main(['new-object', 'gear', '--dir', str(tmp_path), '--what', 'A gear.', '--json']) == 0
    result = json.loads(capsys.readouterr().out)
    assert result['ok'] is True and result['result']['path'].endswith('gear.svg')
    assert main(['lint', str(tmp_path), '--tokens', TOKENS]) == 0


def test_a_bad_name_is_refused_with_exit_4(tmp_path, capsys):
    assert main(['new-object', 'Gear', '--dir', str(tmp_path), '--what', 'A gear.']) == 4
    assert 'refused' in capsys.readouterr().err


STROKED_PATH = re.compile(r'<path\b[^>]*\bstroke="[^"]*"[^>]*/>')


@pytest.mark.parametrize('kind', sorted(signs.GLYPHS))
def test_every_stroked_sign_path_says_fill_none(kind):
    # An SVG path with no fill is filled black, so look measured the glyph's stroke as a #000000 shape.
    for drawn in STROKED_PATH.findall(signs.GLYPHS[kind]):
        assert 'fill="none"' in drawn, drawn


def test_a_blocked_state_file_passes_the_look_geometry(tmp_path):
    new_object.run('lamp', str(tmp_path), 'A lamp.', 'idle', None, None, None, None, TOKENS)
    new_object.run('lamp', str(tmp_path), 'A lamp.', 'blocked', None, None, None, None, TOKENS)
    result = look.run(str(tmp_path / 'lamp--blocked.svg'), TOKENS)
    problems = [problem for measured in result['files'].values() for problem in measured.get('problems', [])]
    assert not any('#000000' in problem for problem in problems), problems


def test_no_example_sign_has_a_stroked_path_without_fill():
    unfilled = ['{}:{}'.format(path.name, element.line)
                for path in sorted((ROOT / 'examples').rglob('*.svg'))
                for element in svg.walk(svg.parse(path.read_text(encoding='utf-8')))
                if element.tag == 'path' and 'stroke' in element.attrs and 'fill' not in element.attrs
                and svg.inside_class(element, 'sign')]
    assert unfilled == []


def _base_with_a_drawn_body(tmp_path):
    new_object.run('cargo-box', str(tmp_path), 'A box of cargo.', 'idle', (120, 100), None, None, 'wood', TOKENS)
    base = tmp_path / 'cargo-box.svg'
    drawn = '<circle cx="60" cy="40" r="9" fill="#ffffff"/>\n    </g>\n  </g>\n</svg>'
    base.write_text(base.read_text(encoding='utf-8').replace('    </g>\n  </g>\n</svg>', drawn), encoding='utf-8')
    return base


def test_a_state_file_copies_the_desc_and_the_drawing_of_the_base_file(tmp_path):
    _base_with_a_drawn_body(tmp_path)
    created = new_object.run('cargo-box', str(tmp_path), None, 'blocked', None, None, None, None, TOKENS)
    root = svg.parse((tmp_path / 'cargo-box--blocked.svg').read_text(encoding='utf-8'))
    assert svg.text_of(root, 'desc') == 'A box of cargo.' and created.material == 'wood'
    assert any(element.tag == 'circle' and element.attrs.get('r') == '9' for element in svg.walk(root))
    assert created.canvas == (120, 100, 92, 60)
    assert main(['lint', str(tmp_path), '--tokens', TOKENS]) == 0


def test_a_moving_state_file_moves_the_copied_drawing_but_not_its_shadow(tmp_path):
    _base_with_a_drawn_body(tmp_path)
    new_object.run('cargo-box', str(tmp_path), None, 'working', None, None, None, None, TOKENS)
    root = svg.parse((tmp_path / 'cargo-box--working.svg').read_text(encoding='utf-8'))
    motion = next(element for element in svg.walk(root) if 'motion' in svg.classes(element))
    assert any(element.attrs.get('r') == '9' for element in svg.walk(motion))
    assert not any('shadow' in svg.classes(element) for element in svg.walk(motion))
    assert main(['lint', str(tmp_path), '--tokens', TOKENS]) == 0


def test_a_state_file_refuses_a_what_or_material_that_differs_from_the_base(tmp_path, capsys):
    _base_with_a_drawn_body(tmp_path)
    with pytest.raises(Refused, match='desc'):
        new_object.run('cargo-box', str(tmp_path), 'Another box.', 'blocked', None, None, None, None, TOKENS)
    with pytest.raises(Refused, match='material'):
        new_object.run('cargo-box', str(tmp_path), None, 'blocked', None, None, None, 'paper', TOKENS)
    assert main(['new-object', 'cargo-box', '--dir', str(tmp_path), '--state', 'blocked', '--what', 'Other.']) == 4
    assert main(['new-object', 'cargo-box', '--dir', str(tmp_path), '--state', 'blocked',
                 '--what', 'A box of cargo.', '--material', 'wood']) == 0


def test_the_base_file_still_needs_what(tmp_path, capsys):
    assert main(['new-object', 'gear', '--dir', str(tmp_path)]) == 4
    assert '--what' in capsys.readouterr().err
