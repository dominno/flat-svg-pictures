"""The digest command: the use case on its own, and the command line end to end."""
import json

from flat_svg_pictures.app import digest
from flat_svg_pictures.cli.main import main


def test_the_use_case_returns_its_result():
    assert digest.run('x')  # scaffold: assert the real behaviour


def test_the_command_prints_json(capsys):
    assert main(['digest', 'x', '--json']) == 0
    assert json.loads(capsys.readouterr().out)['ok'] is True
