"""capture: a PNG of a picture at a moment of its animation, through the optional browser port."""
import json

import pytest

from flat_svg_pictures.app import capture
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.port import browser
from helpers import view
from test_browser_port import FakeBrowser


def test_the_use_case_takes_the_size_from_the_svg_and_scales_it(tmp_path):
    (tmp_path / 'a.svg').write_text(view('', 40, 30), encoding='utf-8')
    fake = FakeBrowser()
    with browser.use.bound(fake):
        result = capture.run(str(tmp_path / 'a.svg'), str(tmp_path / 'a.png'), None, 2, 1.5, False)
    shot = fake.shots[0]
    assert (shot.width, shot.height, shot.scale, shot.at) == (40, 30, 2, 1.5) and result.bytes == 1234


def test_the_use_case_refuses_a_bad_request(tmp_path):
    (tmp_path / 'a.svg').write_text(view('', 40, 30), encoding='utf-8')
    with browser.use.bound(FakeBrowser()):
        for out, scale, at in (('a.jpg', 1, 0), ('a.png', 9, 0), ('a.png', 1, -1)):
            with pytest.raises(Refused):
                capture.run(str(tmp_path / 'a.svg'), str(tmp_path / out), None, scale, at, False)


def test_without_a_browser_the_command_says_not_run_and_fails(tmp_path, capsys):
    (tmp_path / 'a.svg').write_text(view('', 40, 30), encoding='utf-8')
    with browser.use.bound(FakeBrowser(missing='Playwright is not installed')):
        code = main(['capture', str(tmp_path / 'a.svg'), '--out', str(tmp_path / 'a.png'), '--json'])
    assert code == 1
    assert json.loads(capsys.readouterr().out)['message'].startswith('not run:')
