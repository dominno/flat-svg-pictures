"""new-object: scaffold one catalogue object (base file with the states table, or one state file)."""
import json

import pytest

from flat_svg_pictures.app import new_object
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
