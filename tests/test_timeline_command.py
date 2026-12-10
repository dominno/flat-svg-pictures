"""timeline: a story timeline spec becomes CSS, printed, written or spliced into an SVG between markers."""
import json

import pytest

from flat_svg_pictures.app import timeline
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core.errors import Refused
from helpers import view

SPEC = {'name': 'trip', 'duration': 8, 'stations': [{'id': 'a', 'x': 50, 'y': 100, 'dwell': 0.8},
                                                    {'id': 'b', 'x': 450, 'y': 100, 'dwell': 0.8, 'react': 'appear'}]}


def write_spec(tmp_path, spec=SPEC):
    path = tmp_path / 'trip.json'
    path.write_text(json.dumps(spec), encoding='utf-8')
    return str(path)


def test_the_use_case_splices_the_css_into_the_svg(tmp_path):
    target = tmp_path / 'v.svg'
    target.write_text(view('<g class="trip-token"/>', style='/* timeline:trip begin */ /* timeline:trip end */'),
                      encoding='utf-8')
    result = timeline.run(write_spec(tmp_path), None, str(target))
    text = target.read_text(encoding='utf-8')
    assert result.written == str(target) and '@keyframes trip-travel' in text and '/* timeline:trip end */' in text
    timeline.run(write_spec(tmp_path), None, str(target))
    assert target.read_text(encoding='utf-8') == text  # splicing again changes nothing


def test_the_use_case_refuses_a_spec_that_is_not_json(tmp_path):
    (tmp_path / 'bad.json').write_text('{', encoding='utf-8')
    with pytest.raises(Refused):
        timeline.run(str(tmp_path / 'bad.json'), None, None)


def test_the_command_prints_the_arrivals_as_json(tmp_path, capsys):
    assert main(['timeline', write_spec(tmp_path), '--out', str(tmp_path / 'trip.css'), '--json']) == 0
    result = json.loads(capsys.readouterr().out)['result']
    assert [row['id'] for row in result['arrivals']] == ['a', 'b'] and result['written'].endswith('trip.css')
    assert (tmp_path / 'trip.css').read_text(encoding='utf-8').startswith('/* timeline:trip begin */')


def test_the_command_refuses_too_many_stations(tmp_path):
    stations = [{'id': 's{}'.format(n), 'x': n * 40, 'y': 0, 'dwell': 0.4} for n in range(8)]
    assert main(['timeline', write_spec(tmp_path, dict(SPEC, stations=stations))]) == 4
