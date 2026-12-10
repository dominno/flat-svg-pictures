"""The timeline command: the use case on its own, and the command line end to end."""
import json

from flat_svg_pictures.app import timeline
from flat_svg_pictures.cli.main import main


def test_the_use_case_returns_its_result():
    assert timeline.run('x')  # scaffold: assert the real behaviour


def test_the_command_prints_json(capsys):
    assert main(['timeline', 'x', '--json']) == 0
    assert json.loads(capsys.readouterr().out)['ok'] is True
