"""scale-check: one scale per class in a view, read from data-class and data-s marks."""
import json

from flat_svg_pictures.app import scale_check
from flat_svg_pictures.cli.main import main
from helpers import view

MARKED = view('<g data-class="robot" data-s="0.5" transform="translate(10 150) scale(0.5)"><rect/></g>'
              '<g data-class="robot" data-s="0.5" transform="translate(90 150) scale(0.5)"><rect/></g>')


def test_the_use_case_reports_the_classes(tmp_path):
    (tmp_path / 'v.svg').write_text(MARKED, encoding='utf-8')
    report = scale_check.run(str(tmp_path / 'v.svg'))
    assert report.classes == {'robot': [0.5, 0.5]} and report.findings == []


def test_the_command_fails_two_scales_of_one_class(tmp_path, capsys):
    (tmp_path / 'v.svg').write_text(MARKED.replace('data-s="0.5" transform="translate(90 150) scale(0.5)"',
                                                   'data-s="0.7" transform="translate(90 150) scale(0.7)"'),
                                    encoding='utf-8')
    assert main(['scale-check', str(tmp_path / 'v.svg'), '--json']) == 1
    assert json.loads(capsys.readouterr().out)['findings'][0]['rule'] == 'scale'


def test_an_unmarked_view_fails(tmp_path):
    (tmp_path / 'v.svg').write_text(view('<rect/>'), encoding='utf-8')
    assert main(['scale-check', str(tmp_path / 'v.svg')]) == 1
