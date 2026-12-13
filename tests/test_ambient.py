"""Ambient motion: parts that move all the time, independently of the token (a gear turning, an hourglass), each on
its own period that divides the timeline duration, eased (linear only for whole turns), at most 3 Hz, still under
reduced motion, and measured by look over its own period."""
import json

import pytest

from flat_svg_pictures.core import css, lint, look, timeline
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.look_scene import declarations

FILL = '#000000'
STATIONS = [{'id': 'a', 'x': 50, 'y': 100, 'dwell': 0.8, 'react': 'none'},
            {'id': 'b', 'x': 450, 'y': 100, 'dwell': 1.0, 'react': 'none'}]


def spec(*rows, **extra):
    return dict({'name': 'trip', 'duration': 9, 'stations': STATIONS, 'ambient': list(rows)}, **extra)


def rule(plan, selector):
    return ' '.join(body for prelude, body in css.blocks(css.strip_comments(plan.css)) if prelude == selector)


def frames(plan, name):
    return [(stop.at, declarations(stop.declarations)) for stop in css.keyframes(plan.css)[name]]


def gear(degrees):
    return 'translate(48px, 40px) rotate({}deg) translate(-48px, -40px)'.format(degrees)


def picture(plan, body, width=600):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="{0}" height="200" viewBox="0 0 {0} 200" role="img" '
            'data-view="t"><title>t</title><style>{1}</style>{2}</svg>'.format(width, plan.css, body))


def test_a_whole_turn_spins_linearly_once_per_period_and_stands_still_at_rest():
    plan = timeline.plan(spec({'id': 'gear', 'kind': 'turn', 'period': 4.5, 'origin': [48, 40]}))
    assert frames(plan, 'trip-ambient-gear') == [(at, {'transform': gear(angle)}) for at, angle in
                                                 [(0, 0), (25, 90), (50, 180), (75, 270), (100, 360)]]
    still = declarations(rule(plan, '.trip-ambient-gear'))
    assert still['animation'] == 'trip-ambient-gear 4.5s linear infinite' and still['transform'] == gear(0)
    assert '.trip-ambient-gear' in plan.css.split('@media')[-1] and 'trip-ambient-gear' in plan.targets


def test_a_turn_with_an_angle_goes_back_and_forth_eased():
    plan = timeline.plan(spec({'id': 'fan', 'kind': 'turn', 'period': 3, 'origin': [48, 40], 'angle': -30}))
    assert [row['transform'] for _, row in frames(plan, 'trip-ambient-fan')] == [gear(0), gear(-30), gear(0)]
    assert 'ease-in-out infinite' in rule(plan, '.trip-ambient-fan')


def test_sweep_and_swing_rock_count_times_from_at_then_rest_until_the_period_ends():
    plan = timeline.plan(spec({'id': 'lens', 'kind': 'sweep', 'period': 4.5, 'dx': -8, 'count': 2, 'move': 0.6,
                               'at': 1.5},
                              {'id': 'bell', 'kind': 'swing', 'period': 9, 'origin': [48, 40], 'angle': 10,
                               'move': 0.4}))
    lens = frames(plan, 'trip-ambient-lens')
    assert [row['transform'] for _, row in lens] == ['translate(0px, 0px)', 'translate(0px, 0px)',
                                                     'translate(-8px, 0px)', 'translate(8px, 0px)',
                                                     'translate(0px, 0px)', 'translate(0px, 0px)']
    assert [at for at, _ in lens] == pytest.approx([0, 1.5 / .045, 2.1 / .045, 2.7 / .045, 3.3 / .045, 100], abs=1e-3)
    bell = [row['transform'] for _, row in frames(plan, 'trip-ambient-bell')]
    assert bell == [gear(0), gear(10), gear(-10), gear(0), gear(0)]


def test_a_sequence_steps_through_its_poses_and_its_still_is_the_pose_at_still():
    hourglass = {'id': 'sand', 'kind': 'sequence', 'period': 9, 'origin': [48, 42.5], 'still': 1.5,
                 'poses': [{'t': 0}, {'t': 3, 'scale': 0, 'opacity': 0.5},
                           {'t': 4.5, 'scale': [1, 0], 'origin': [48, 25.5], 'rotate': 180, 'opacity': 0},
                           {'t': 9, 'rotate': 360}]}
    plan = timeline.plan(spec(hourglass))
    stops = frames(plan, 'trip-ambient-sand')
    assert stops[0][1] == {'transform': 'translate(48px, 42.5px) rotate(0deg) scale(1, 1) translate(-48px, -42.5px)',
                           'opacity': '1'}
    assert stops[2][1]['transform'] == 'translate(48px, 25.5px) rotate(180deg) scale(1, 0) translate(-48px, -25.5px)'
    still = declarations(rule(plan, '.trip-ambient-sand'))  # halfway through the first stroke, linearly
    assert still['transform'] == 'translate(48px, 42.5px) rotate(0deg) scale(0.5, 0.5) translate(-48px, -42.5px)'
    assert still['opacity'] == '0.75'


def test_the_period_must_divide_the_duration_and_the_command_names_it(tmp_path, capsys):
    with pytest.raises(Refused) as problem:
        timeline.plan(spec({'id': 'gear', 'kind': 'turn', 'period': 4, 'origin': [48, 40]}))
    assert 'period 4 s' in str(problem.value) and 'duration 9 s' in str(problem.value)
    from flat_svg_pictures.cli.main import main
    path = tmp_path / 'spec.json'
    path.write_text(json.dumps(spec({'id': 'gear', 'kind': 'turn', 'period': 4, 'origin': [48, 40]})))
    assert main(['timeline', str(path)]) == 4
    assert 'period 4 s' in capsys.readouterr().err


@pytest.mark.parametrize('row, words', [
    ({'kind': 'spin', 'period': 3}, 'kind'),
    ({'kind': 'turn', 'period': 3}, 'origin'),
    ({'kind': 'turn', 'period': 1, 'origin': [0, 0]}, '3 Hz'),  # a quarter turn in 0.25 s
    ({'kind': 'sweep', 'period': 3, 'dx': 4, 'move': 0.3}, '3 Hz'),
    ({'kind': 'sweep', 'period': 3, 'dx': 4, 'count': 2, 'move': 1, 'at': 1}, 'period'),
    ({'kind': 'sweep', 'period': 3}, 'dx'),
    ({'kind': 'swing', 'period': 3, 'origin': [0, 0], 'angle': 0}, 'angle'),
    ({'kind': 'sweep', 'period': 3, 'dx': 4, 'spin': 1}, 'spin'),
    ({'kind': 'sequence', 'period': 3, 'poses': [{'t': 0}, {'t': 3, 'dx': 4}]}, 'first'),
    ({'kind': 'sequence', 'period': 3, 'poses': [{'t': 0}, {'t': 0.2, 'dx': 4}, {'t': 3}]}, '3 Hz'),
    ({'kind': 'sequence', 'period': 3, 'poses': [{'t': 0}, {'t': 2}]}, 't'),
    ({'kind': 'sequence', 'period': 3, 'poses': [{'t': 0}, {'t': 1, 'size': 2}, {'t': 3}]}, 'size'),
    ({'kind': 'turn', 'period': 3, 'origin': [0, 0], 'still': 4}, 'still'),
    ({'kind': 'turn', 'period': 0, 'origin': [0, 0]}, 'period'),
])
def test_ambient_rows_refuse_unclear_or_unsafe_motion(row, words):
    with pytest.raises(Refused) as problem:
        timeline.plan(spec(dict({'id': 'x'}, **row)))
    assert words in str(problem.value)


def test_a_one_shot_plan_refuses_ambient_loops():
    with pytest.raises(Refused) as problem:
        timeline.plan({'name': 'glyph', 'duration': 2, 'loop': False,
                       'parts': [{'id': 'lock', 'at': 0.5, 'react': 'lift', 'dy': 3}],
                       'ambient': [{'id': 'gear', 'kind': 'turn', 'period': 2, 'origin': [0, 0]}]})
    assert 'ambient' in str(problem.value)


def test_ambient_alone_is_a_looping_plan_that_passes_lint_and_look():
    plan = timeline.plan({'name': 'mill', 'duration': 6, 'ambient': [
        {'id': 'gear', 'kind': 'turn', 'period': 3, 'origin': [300, 100]}]})
    text = picture(plan, '<g class="mill-ambient-gear"><rect x="280" y="80" width="40" height="40" rx="6" '
                         'fill="#000000"/></g>')
    assert lint.check_files({'v.svg': text}, {'c': FILL}) == []  # no linear warning: it is a whole turn
    result = look.measure(text, {'c': FILL}, plan=plan)
    measures = {measure.name: measure for measure in result.measures}
    assert result.ok and measures['loop_difference'].value == 0, result.motion
    assert result.motion['source'] == 'timeline plan'


def test_look_samples_an_ambient_loop_over_its_own_period():
    """A sweep with a 2 s period pushes the only subject off the canvas at 1.5 s in every lap: look must see it at
    1.5, 3.5, 5.5 and 7.5 s, which it only does when it reads the loop on its own clock."""
    plan = timeline.plan({'name': 'mill', 'duration': 8, 'ambient': [
        {'id': 'arm', 'kind': 'sweep', 'period': 2, 'dx': 500, 'count': 1, 'move': 0.5, 'at': 1}]})
    text = picture(plan, '<g class="mill-ambient-arm"><rect x="280" y="80" width="40" height="40" rx="6" '
                         'fill="#000000"/></g>')
    result = look.measure(text, {'c': FILL}, plan=plan)
    assert not result.ok
    assert {1.5, 3.5, 5.5, 7.5} <= set(result.motion['blank_times'])


def test_look_turns_a_whole_turn_between_its_stops_not_through_a_shrunken_matrix():
    """At 1/8 of a turn the sampled pose is a real 45 degree rotation: a dot 110 px from the pivot passes over the
    top edge there, while the straight average of the 0 and 90 degree matrices would keep it on the canvas."""
    plan = timeline.plan({'name': 'mill', 'duration': 8, 'ambient': [
        {'id': 'arm', 'kind': 'turn', 'period': 8, 'origin': [300, 100]}]})
    text = picture(plan, '<g class="mill-ambient-arm"><rect x="219.2" y="19.2" width="6" height="6" rx="3" '
                         'fill="#000000"/></g>')
    result = look.measure(text, {'c': FILL}, plan=plan)
    assert 1.0 in result.motion['blank_times'] and 0.0 not in result.motion['blank_times']


def test_into_refuses_a_view_without_the_ambient_part(tmp_path):
    from flat_svg_pictures.app import timeline as use_case
    path = tmp_path / 'mill.json'
    path.write_text(json.dumps({'name': 'mill', 'duration': 6, 'ambient': [
        {'id': 'gear', 'kind': 'turn', 'period': 3, 'origin': [0, 0]}]}), encoding='utf-8')
    target = tmp_path / 'v.svg'
    target.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><style>/* timeline:mill begin */ '
                      '/* timeline:mill end */</style><g class="gear"/></svg>', encoding='utf-8')
    with pytest.raises(Refused) as problem:
        use_case.run(str(path), None, str(target))
    assert 'mill-ambient-gear' in str(problem.value)
