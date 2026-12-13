"""One-shot timelines ("loop": false): a state change plays once and holds its end pose; reduced motion shows the
end pose; look samples it (blank frames, end pose) instead of reporting "not run"."""
import pytest

from flat_svg_pictures.core import css, lint, look, timeline
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.look_scene import declarations

SHUT = {'name': 'glyph', 'duration': 2, 'loop': False,
        'parts': [{'id': 'lock', 'at': 0.8, 'react': 'lift', 'dy': 3, 'move': 0.6}]}
PART = '<g class="glyph-at-lock-part"><rect x="20" y="20" width="40" height="40" rx="6" fill="#000000"/></g>'


def picture(plan, body=PART):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img" '
            'data-view="t"><title>t</title><style>' + plan.css + '</style>' + body + '</svg>')


def rule(plan, selector):
    return ' '.join(body for prelude, body in css.blocks(css.strip_comments(plan.css)) if prelude == selector)


def test_a_one_shot_part_plays_once_and_holds_its_end_pose():
    plan = timeline.plan(SHUT)
    assert plan.loop is False and plan.arrivals == [] and plan.stops == 0
    frames = css.keyframes(plan.css)['glyph-at-lock-part']
    assert [(stop.at, declarations(stop.declarations)['transform']) for stop in frames] == [
        (0, 'translate(0px, 0px)'), (40, 'translate(0px, 0px)'), (70, 'translate(0px, 3px)'),
        (100, 'translate(0px, 3px)')]
    still = declarations(rule(plan, '.glyph-at-lock-part'))
    assert still['animation'] == 'glyph-at-lock-part 2s ease-in-out 1 both' and 'infinite' not in plan.css
    assert still['transform'] == 'translate(0px, 3px)'  # reduced motion and no animation: the end pose
    assert '.glyph-at-lock-part' in plan.css.split('@media')[-1]


def test_a_one_shot_press_comes_back_up_and_its_mark_stays():
    plan = timeline.plan({'name': 'seal', 'duration': 3, 'loop': False,
                          'parts': [{'id': 'stamp', 'at': 0.5, 'react': 'press', 'depth': 4, 'mark': True}]})
    frames = css.keyframes(plan.css)['seal-at-stamp-part']
    assert declarations(frames[-1].declarations)['transform'] == 'translateY(0px)'
    assert declarations(rule(plan, '.seal-at-stamp-part'))['transform'] == 'translateY(0px)'
    mark = css.keyframes(plan.css)['seal-at-stamp-mark']
    assert [declarations(stop.declarations)['opacity'] for stop in mark] == ['0', '0', '1', '1']


def test_a_looping_parts_plan_returns_and_closes_the_loop():
    plan = timeline.plan(dict(SHUT, loop=True))
    frames = css.keyframes(plan.css)['glyph-at-lock-part']
    assert plan.loop is True and frames[0].declarations == frames[-1].declarations
    assert 'infinite' in rule(plan, '.glyph-at-lock-part')


@pytest.mark.parametrize('change, words', [
    ({'loop': 'no'}, 'loop'),
    ({'parts': [{'id': 'lock', 'at': 0.8, 'react': 'lift', 'dy': 3, 'hold': 1}]}, 'hold'),
    ({'parts': [{'id': 'lock', 'at': 1.8, 'react': 'lift', 'dy': 3}]}, 'duration'),
    ({'parts': [{'id': 'lock', 'at': 0.8, 'react': 'bob'}]}, 'react'),
    ({'parts': []}, 'parts'),
    ({'stations': [{'id': 'a', 'x': 0, 'y': 0, 'dwell': 1}, {'id': 'b', 'x': 90, 'y': 0, 'dwell': 1}]}, 'loop'),
])
def test_one_shot_specs_refuse_what_cannot_hold_an_end_pose(change, words):
    with pytest.raises(Refused) as problem:
        timeline.plan(dict(SHUT, **change))
    assert words in str(problem.value)


def test_the_one_shot_css_passes_the_lint():
    assert lint.check_files({'v.svg': picture(timeline.plan(SHUT))}, {'c': '#000000'}) == []


def test_look_samples_a_one_shot_plan_and_its_end_pose():
    plan = timeline.plan(SHUT)
    result = look.measure(picture(plan), {'c': '#000000'}, plan=plan)
    measures = {measure.name: measure for measure in result.measures}
    assert result.ok, result
    assert result.motion['source'] == 'timeline plan (one-shot)' and result.motion['samples'] > 3
    assert measures['loop_difference'].value is None and result.motion['end_time'] == 2


def test_look_reports_a_one_shot_end_pose_that_leaves_the_canvas():
    plan = timeline.plan(dict(SHUT, parts=[{'id': 'lock', 'at': 0.8, 'react': 'lift', 'dy': 300}]))
    result = look.measure(picture(plan), {'c': '#000000'}, plan=plan)
    assert not result.ok and 2 in result.motion['blank_times']


def test_the_command_says_a_one_shot_plays_once(tmp_path, capsys):
    import json
    from flat_svg_pictures.cli.main import main
    path = tmp_path / 'shut.json'
    path.write_text(json.dumps(SHUT), encoding='utf-8')
    assert main(['timeline', str(path), '--out', str(tmp_path / 'shut.css')]) == 0
    assert 'timeline glyph: 2 s once' in capsys.readouterr().out
    assert main(['timeline', str(path), '--json']) == 0
    assert json.loads(capsys.readouterr().out)['result']['loop'] is False
