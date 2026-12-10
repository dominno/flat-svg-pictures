"""The new-object command: the use case on its own, and the command line end to end."""
import json

from flat_svg_pictures.app import new_object
from flat_svg_pictures.cli.main import main


def test_the_use_case_returns_its_result():
    assert new_object.run('x')  # scaffold: assert the real behaviour


def test_the_command_prints_json(capsys):
    assert main(['new-object', 'x', '--json']) == 0
    assert json.loads(capsys.readouterr().out)['ok'] is True
