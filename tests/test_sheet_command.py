"""sheet: an HTML contact sheet of every picture in a folder, at 1x and 2x."""
import json

from flat_svg_pictures.app import sheet
from flat_svg_pictures.cli.main import main
from helpers import view


def test_the_use_case_lists_every_svg_with_its_size(tmp_path):
    (tmp_path / 'a.svg').write_text(view('', 40, 30), encoding='utf-8')
    (tmp_path / 'broken.svg').write_text('<svg', encoding='utf-8')
    result = sheet.run(str(tmp_path), str(tmp_path / 'index.html'), '', 'Objects')
    html = (tmp_path / 'index.html').read_text(encoding='utf-8')
    assert result.pictures == 2 and 'width="80" height="60"' in html and 'not well-formed' in html


def test_the_command_writes_beside_the_folder_with_relative_sources(tmp_path, capsys):
    (tmp_path / 'pics').mkdir()
    (tmp_path / 'pics' / 'a.svg').write_text(view('', 40, 30), encoding='utf-8')
    assert main(['sheet', str(tmp_path / 'pics'), '--out', str(tmp_path / 'sheet.html'), '--json']) == 0
    assert json.loads(capsys.readouterr().out)['result']['pictures'] == 1
    assert 'src="pics/a.svg"' in (tmp_path / 'sheet.html').read_text(encoding='utf-8')


def test_a_folder_without_pictures_fails(tmp_path):
    assert main(['sheet', str(tmp_path)]) == 1
