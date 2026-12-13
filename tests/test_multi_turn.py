"""A turn through several poses: `angles` lists them in order, each reached in its own move (a list) or one shared
move; the still pose is the last angle, and a sequence that ends at 0 is back at rest without hold or back."""
import pytest

from flat_svg_pictures.core import css, timeline
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.look_scene import declarations


def spec(**react):
    second = dict({'id': 'b', 'x': 450, 'y': 100, 'dwell': 2.4}, **react)
    return {'name': 'trip', 'duration': 12, 'stations': [
        {'id': 'a', 'x': 50, 'y': 100, 'dwell': 0.8, 'react': 'none'}, second]}


def dial(degrees):
    return 'translate(42px, 53px) rotate({}deg) translate(-42px, -53px)'.format(degrees)


def rule(plan, selector):
    return ' '.join(body for prelude, body in css.blocks(css.strip_comments(plan.css)) if prelude == selector)


def test_a_turn_visits_each_angle_in_its_own_move_and_rests_when_it_ends_at_zero():
    plan = timeline.plan(spec(react='turn', angles=[150, -60, 0], origin=[42, 53], delay=0.2, move=[1.0, 0.8, 0.7]))
    frames = css.keyframes(plan.css)['trip-at-b-part']
    start = next(row.arrive for row in plan.arrivals if row.id == 'b') + 0.2
    assert [declarations(stop.declarations)['transform'] for stop in frames] == [
        dial(0), dial(0), dial(150), dial(-60), dial(0), dial(0)]
    assert [stop.at for stop in frames][1:5] == pytest.approx(
        [start / .12, (start + 1) / .12, (start + 1.8) / .12, (start + 2.5) / .12], abs=1e-3)
    assert declarations(rule(plan, '.trip-at-b-part'))['transform'] == dial(0)  # the still pose: the last angle


def test_one_shared_move_and_a_last_angle_that_holds_and_returns():
    plan = timeline.plan(spec(react='turn', angles=[90, 45], origin=[42, 53], move=0.5, back=0.6))
    frames = css.keyframes(plan.css)['trip-at-b-part']
    values = [declarations(stop.declarations)['transform'] for stop in frames]
    assert values == [dial(0), dial(0), dial(90), dial(45), dial(45), dial(0)]
    assert frames[-2].at == pytest.approx(100 - 0.6 / 12 * 100, abs=1e-3)
    assert declarations(rule(plan, '.trip-at-b-part'))['transform'] == dial(45)


def test_a_one_shot_multi_step_turn_holds_its_last_angle():
    plan = timeline.plan({'name': 'safe', 'duration': 4, 'loop': False, 'parts': [
        {'id': 'dial', 'at': 0.4, 'react': 'turn', 'angles': [120, 30], 'origin': [42, 53], 'move': 0.6}]})
    frames = css.keyframes(plan.css)['safe-at-dial-part']
    assert declarations(frames[-1].declarations)['transform'] == dial(30)


@pytest.mark.parametrize('react, words', [
    ({'angles': [150, -60, 0], 'angle': 30}, 'angle'),
    ({'angles': []}, 'angles'),
    ({'angles': [0, 90]}, 'angles'),
    ({'angles': [90, 90]}, 'angles'),
    ({'angles': [90, 400]}, 'angles'),
    ({'angles': [90, 0], 'move': [0.5]}, 'move'),
    ({'angles': [90, 0], 'move': [0.5, 0.2]}, '3 Hz'),
    ({'angles': [90, 0], 'hold': 1}, 'hold'),
    ({'angle': 90, 'move': [0.5]}, 'move'),
])
def test_multi_step_turns_refuse_unclear_poses(react, words):
    with pytest.raises(Refused) as problem:
        timeline.plan(spec(react='turn', origin=[42, 53], **react))
    assert words in str(problem.value)
