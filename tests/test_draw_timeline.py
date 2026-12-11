"""Drawing timelines: independent or alongside travel; validated before mutation."""
import json

import pytest

from flat_svg_pictures.app import timeline as usecase
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core import css, draw, timeline
from flat_svg_pictures.core.errors import Refused
from helpers import view
from test_timeline_command import SPEC as TRAVEL

SPEC = {'name': 'sketch', 'duration': 4, 'draw': [
    {'id': 'rim', 't0': 0.4, 'd': 1}, {'id': 'handle', 't0': 1.6, 'd': 1.2}]}
BODY = '<path id="rim" pathLength="1"/><path id="handle" pathLength="1"/>'
MARKERS = '/* timeline:sketch begin */ /* timeline:sketch end */'


def test_draw_only_plan_is_eased_once_with_delays_and_a_finished_reduced_pose():
    plan = timeline.plan(SPEC)
    assert plan.arrivals == [] and plan.stops == 0
    assert len(css.animations(plan.css)) == len(css.keyframes(plan.css)) == 2
    assert 'animation: sketch-draw-0 1s ease-in-out 0.4s both' in plan.css
    assert 'animation: sketch-draw-1 1.2s ease-in-out 1.6s both' in plan.css
    assert 'infinite' not in plan.css and 'stroke-dasharray: 1' in plan.css
    assert css.has_reduced_motion(plan.css) and 'stroke-dashoffset: 0 !important' in plan.css
    for stops in css.keyframes(plan.css).values():
        assert [stop.declarations for stop in stops] == ['stroke-dashoffset: 1', 'stroke-dashoffset: 0']
    assert '[data-ink-owner="rim"]' in plan.css
    assert plan.css == timeline.plan(json.loads(json.dumps(SPEC))).css


def test_draw_can_accompany_the_existing_travel_timeline():
    original = timeline.plan(TRAVEL)
    mixed = timeline.plan(dict(TRAVEL, draw=SPEC['draw']))
    assert mixed.arrivals == original.arrivals and mixed.stops == original.stops
    assert len(css.keyframes(mixed.css)) == len(css.keyframes(original.css)) + 2


@pytest.mark.parametrize('rows', [None, [], {}, [None], [{'id': 'rim', 't0': 0}],
                                  [{'id': 'rim', 't0': 0, 'd': 1, 'extra': 1}],
                                  [{'id': 'bad id', 't0': 0, 'd': 1}],
                                  [{'id': 'rim', 't0': -1, 'd': 1}],
                                  [{'id': 'rim', 't0': 0, 'd': 0.2}],
                                  [{'id': 'rim', 't0': 3.5, 'd': 1}],
                                  [{'id': 'rim', 't0': True, 'd': 1}],
                                  [{'id': 'rim', 't0': 0, 'd': float('nan')}],
                                  [{'id': 'rim', 't0': float('inf'), 'd': 1}],
                                  [{'id': 'rim', 't0': 0, 'd': 1}, {'id': 'rim', 't0': 1, 'd': 1}],
                                  [{'id': 'rim', 't0': 0, 'd': 1}, {'id': 'handle', 't0': 0.9, 'd': 1}],
                                  [{'id': 'rim', 't0': 2, 'd': 1}, {'id': 'handle', 't0': 0, 'd': 1}]])
def test_bad_draw_entries_are_refused(rows):
    with pytest.raises(Refused):
        timeline.plan(dict(SPEC, draw=rows))


def test_draw_respects_the_combined_keyframe_budget():
    rows = [{'id': 'p{}'.format(i), 't0': i / 2, 'd': 0.4} for i in range(12)]
    assert len(css.keyframes(timeline.plan(dict(SPEC, duration=8, draw=rows)).css)) == 12
    with pytest.raises(Refused, match='budget'):
        timeline.plan(dict(TRAVEL, draw=rows))
    with pytest.raises(Refused, match='at most'):
        timeline.plan(dict(SPEC, duration=8, draw=rows + [{'id': 'last', 't0': 6, 'd': 1}]))


def test_splicing_validates_ids_before_writing_and_is_idempotent(tmp_path, capsys):
    spec, target = tmp_path / 'draw.json', tmp_path / 'ink.svg'
    spec.write_text(json.dumps(SPEC))
    target.write_text(view(BODY, style=MARKERS))
    assert main(['timeline', str(spec), '--into', str(target), '--json']) == 0
    assert json.loads(capsys.readouterr().out)['result']['arrivals'] == []
    first = target.read_bytes()
    usecase.run(str(spec), None, str(target))
    assert first == target.read_bytes()
    for body in ('', BODY + '<path id="rim" pathLength="1"/>', BODY.replace('pathLength="1"', '')):
        source = view(body, style=MARKERS)
        target.write_text(source)
        with pytest.raises(Refused, match='draw-ids'):
            usecase.run(str(spec), None, str(target))
        assert target.read_text() == source


def test_css_only_output_is_available_without_a_document(tmp_path):
    spec, target = tmp_path / 'draw.json', tmp_path / 'draw.css'
    spec.write_text(json.dumps(SPEC))
    result = usecase.run(str(spec), str(target), None)
    assert target.read_text() == result.css + '\n'


@pytest.mark.parametrize('change', [{'name': 'Bad'}, {'duration': 0}, {'duration': True},
                                   {'duration': float('nan')}, {'duration': float('inf')}])
def test_draw_only_identity_is_validated(change):
    with pytest.raises(Refused):
        timeline.plan(dict(SPEC, **change))
