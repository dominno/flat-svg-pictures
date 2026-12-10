"""The command line end to end, in this process: what a user or an agent sees."""
import json

import pytest

from flat_svg_pictures import __version__
from flat_svg_pictures.cli.main import main


def test_version(capsys):
    with pytest.raises(SystemExit) as stopped:
        main(['--version'])
    assert stopped.value.code == 0
    assert capsys.readouterr().out.strip() == 'flat-svg-pictures ' + __version__


def test_doctor_reports_json(capsys):
    code = main(['doctor', '--json'])
    report = json.loads(capsys.readouterr().out)
    assert code == (0 if report['ok'] else 1)
    assert report['checks'][0]['name'] == 'python'


def test_an_unknown_command_is_a_usage_error(capsys):
    with pytest.raises(SystemExit) as stopped:
        main(['no-such-command'])
    assert stopped.value.code == 2
