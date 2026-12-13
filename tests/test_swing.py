"""The swing reaction: a part rocks about a pivot by +/- angle for `count` swings, each stroke eased and at least
1/3 s, then rests; an optional mark appears as for press. The still pose is the rest pose with the mark shown."""
import pytest

from flat_svg_pictures.core import css, lint, look, timeline
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.look_scene import declarations

FILL = '#000000'


def spec(**react):
    second = dict({'id': 'b', 'x': 450, 'y': 100, 'dwell': 2.0}, **react)
    return {'name': 'trip', 'duration': 8, 'stations': [
        {'id': 'a', 'x': 50, 'y': 100, 'dwell': 0.8, 'react': 'none'}, second]}


def rule(plan, selector):
    return ' '.join(body for prelude, body in css.blocks(css.strip_comments(plan.css)) if prelude == selector)


def turned(degrees):
    return 'translate(40px, 22px) rotate({}deg) translate(-40px, -22px)'.format(degrees)


def test_swing_rocks_about_the_pivot_count_times_then_rests():
    plan = timeline.plan(spec(react='swing', angle=10, origin=[40, 22], count=4, move=0.4))
    frames = css.keyframes(plan.css)['trip-at-b-part']
    arrive = next(row.arrive for row in plan.arrivals if row.id == 'b')
    assert [declarations(stop.declarations)['transform'] for stop in frames] == [
        turned(0), turned(0), turned(10), turned(-10), turned(10), turned(-10), turned(0), turned(0)]
    assert [stop.at for stop in frames][1:7] == pytest.approx(
        [(arrive + 0.4 * n) / 8 * 100 for n in range(6)], abs=1e-3)
    assert 'ease-in-out infinite' in rule(plan, '.trip-at-b-part')


def test_the_still_pose_of_a_swing_is_the_rest_pose_with_its_mark_shown():
    plan = timeline.plan(spec(react='swing', angle=10, origin=[40, 22], count=2, move=0.5, mark=True))
    still = declarations(rule(plan, '.trip-at-b-part'))
    assert still['transform'] == turned(0)
    assert 'opacity' not in declarations(rule(plan, '.trip-at-b-mark'))  # the mark shows when motion is off
    mark = css.keyframes(plan.css)['trip-at-b-mark']
    arrive = next(row.arrive for row in plan.arrivals if row.id == 'b')
    assert mark[1].at == pytest.approx((arrive + 0.5) / 8 * 100, abs=1e-3)  # as for press: when the first stroke lands
    reduced = plan.css.split('@media')[-1]
    assert '.trip-at-b-part' in reduced and '.trip-at-b-mark' in reduced


def test_a_one_shot_swing_rests_at_the_end():
    plan = timeline.plan({'name': 'bell', 'duration': 3, 'loop': False, 'parts': [
        {'id': 'bell', 'at': 0.5, 'react': 'swing', 'angle': -12, 'origin': [40, 22], 'move': 0.4}]})
    frames = css.keyframes(plan.css)['bell-at-bell-part']
    assert declarations(frames[-1].declarations)['transform'] == turned(0)
    assert len(frames) == 6  # rest, start, -12, 12, rest, held to the end (count defaults to 2)


def test_a_generated_swing_passes_lint_and_look():
    plan = timeline.plan(spec(react='swing', angle=15, origin=[300, 140], mark=True))
    body = ('<g class="trip-at-b-part"><rect x="280" y="140" width="40" height="20" rx="4" fill="#000000"/></g>'
            '<g class="trip-at-b-mark"><rect x="300" y="60" width="20" height="20" rx="4" fill="#000000"/></g>')
    text = ('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="200" viewBox="0 0 600 200" role="img" '
            'data-view="t"><title>t</title><style>' + plan.css + '</style><g class="trip-token"><rect width="10" '
            'height="10" rx="5" fill="#000000"/></g>' + body + '</svg>')
    assert lint.check_files({'v.svg': text}, {'c': FILL}) == []
    result = look.measure(text, {'c': FILL}, plan=plan)
    measures = {measure.name: measure for measure in result.measures}
    assert measures['motion_evidence'].ok and measures['loop_difference'].value == 0, result.motion


@pytest.mark.parametrize('react, words', [
    ({'react': 'swing', 'angle': 10}, 'origin'),
    ({'react': 'swing', 'angle': 0, 'origin': [0, 0]}, 'angle'),
    ({'react': 'swing', 'angle': 10, 'origin': [0, 0], 'count': 0}, 'count'),
    ({'react': 'swing', 'angle': 10, 'origin': [0, 0], 'count': 2.5}, 'count'),
    ({'react': 'swing', 'angle': 10, 'origin': [0, 0], 'move': 0.3}, '3 Hz'),
    ({'react': 'swing', 'angle': 10, 'origin': [0, 0], 'hold': 1}, 'hold'),
    ({'react': 'swing', 'angle': 10, 'origin': [0, 0], 'back': 1}, 'back'),
    ({'react': 'swing', 'angle': 10, 'origin': [0, 0], 'count': 9, 'move': 0.4}, 'loop'),
    ({'react': 'lift', 'dy': 4, 'count': 2}, 'count'),
])
def test_swing_refuses_missing_or_unsafe_parameters(react, words):
    with pytest.raises(Refused) as problem:
        timeline.plan(spec(**react))
    assert words in str(problem.value)
