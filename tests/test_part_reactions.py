"""Part reactions: a station turns, lifts or presses one part (class <name>-at-<id>-part) and may leave a mark
(<name>-at-<id>-mark); eased, at most 3 Hz, the still pose is the reacted pose, the loop has no seam."""
import pytest

from flat_svg_pictures.core import css, lint, look, timeline
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.look_scene import declarations

FILL = '#000000'
BOX = '<rect x="20" y="20" width="40" height="40" rx="6" fill="#000000"/>'


def spec(**react):
    second = dict({'id': 'b', 'x': 450, 'y': 100, 'dwell': 2.0}, **react)
    return {'name': 'trip', 'duration': 8, 'stations': [
        {'id': 'a', 'x': 50, 'y': 100, 'dwell': 0.8, 'react': 'none'}, second]}


def picture(plan, body=''):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="200" viewBox="0 0 600 200" role="img" '
            'data-view="t"><title>t</title><style>' + plan.css + '</style>' + BOX +
            '<g class="trip-token"><rect width="10" height="10" rx="5" fill="#000000"/></g>' + body + '</svg>')


def rule(plan, selector):
    return ' '.join(body for prelude, body in css.blocks(css.strip_comments(plan.css)) if prelude == selector)


def arrive(plan, station):
    return next(row.arrive for row in plan.arrivals if row.id == station)


def test_turn_rotates_the_part_about_its_origin_holds_and_returns():
    plan = timeline.plan(spec(react='turn', angle=-82, origin=[28, 80], move=0.6, hold=1.0))
    pose = 'translate(28px, 80px) rotate(-82deg) translate(-28px, -80px)'
    rest = 'translate(28px, 80px) rotate(0deg) translate(-28px, -80px)'
    frames = css.keyframes(plan.css)['trip-at-b-part']
    at = arrive(plan, 'b') / 8 * 100
    assert [declarations(stop.declarations)['transform'] for stop in frames] == [rest, rest, pose, pose, rest, rest]
    assert [stop.at for stop in frames][1:5] == pytest.approx([at, at + 7.5, at + 20, at + 27.5], abs=1e-3)
    still = declarations(rule(plan, '.trip-at-b-part'))
    assert still['transform'] == pose and 'ease-in-out infinite' in still['animation']
    assert '.trip-at-b-part' in plan.css.split('@media')[-1]  # reduced motion shows the reacted pose


def test_lift_moves_the_part_by_dx_and_dy_and_comes_back_by_the_loop_end_by_default():
    plan = timeline.plan(spec(react='lift', dy=-12, dx=3))
    frames = css.keyframes(plan.css)['trip-at-b-part']
    values = [declarations(stop.declarations)['transform'] for stop in frames]
    assert values[0] == values[-1] == 'translate(0px, 0px)' and 'translate(3px, -12px)' in values
    assert frames[-2].at == pytest.approx(100 - 0.35 / 8 * 100, abs=1e-3)  # back at rest when the loop closes
    assert declarations(rule(plan, '.trip-at-b-part'))['transform'] == 'translate(3px, -12px)'


def test_press_goes_down_and_up_and_its_mark_stays_until_the_loop_ends():
    plan = timeline.plan(spec(react='press', depth=6.5, mark=True, delay=0.2, move=0.5))
    frames = css.keyframes(plan.css)['trip-at-b-part']
    assert [declarations(stop.declarations)['transform'] for stop in frames] == [
        'translateY(0px)', 'translateY(0px)', 'translateY(6.5px)', 'translateY(0px)', 'translateY(0px)']
    mark = css.keyframes(plan.css)['trip-at-b-mark']
    land = (arrive(plan, 'b') + 0.2 + 0.5) / 8 * 100
    assert [stop.at for stop in mark][1] == pytest.approx(land, abs=1e-3)
    assert [declarations(stop.declarations)['opacity'] for stop in mark] == ['0', '0', '1', '1', '0', '0']
    assert mark[3].at == pytest.approx(7.5 / 8 * 100, abs=1e-3)  # gone with the token, at the timeline's end
    assert '.trip-at-b-mark' in plan.css.split('@media')[-1]


def test_generated_part_motion_passes_lint_and_look_measures_it_as_planned():
    plan = timeline.plan(spec(react='turn', angle=40, origin=[300, 150], mark=True))
    body = ('<g class="trip-at-b-part"><rect x="280" y="140" width="40" height="20" rx="4" fill="#000000"/></g>'
            '<g class="trip-at-b-mark"><rect x="300" y="60" width="20" height="20" rx="4" fill="#000000"/></g>')
    text = picture(plan, body)
    assert lint.check_files({'v.svg': text}, {'c': FILL}) == []
    result = look.measure(text, {'c': FILL}, plan=plan)
    measures = {measure.name: measure for measure in result.measures}
    assert measures['motion_evidence'].ok and measures['loop_difference'].value == 0, result.motion
    assert result.motion['source'] == 'timeline plan'


def test_the_lint_catches_a_part_class_on_a_placed_group():
    plan = timeline.plan(spec(react='lift', dy=-6))
    text = picture(plan, '<g class="trip-at-b-part" transform="translate(5 5)">' + BOX + '</g>')
    assert [finding.rule for finding in lint.check_files({'v.svg': text}, {'c': FILL})] == ['transform']


@pytest.mark.parametrize('react, words', [
    ({'react': 'turn', 'angle': 30}, 'origin'),
    ({'react': 'turn', 'angle': 0, 'origin': [0, 0]}, 'angle'),
    ({'react': 'turn', 'angle': 30, 'origin': [0, 'x']}, 'origin'),
    ({'react': 'lift'}, 'dx'),
    ({'react': 'press', 'depth': -2}, 'depth'),
    ({'react': 'press', 'move': 0.2}, '3 Hz'),
    ({'react': 'turn', 'angle': 30, 'origin': [0, 0], 'hold': 9}, 'loop'),
    ({'react': 'pulse', 'mark': True}, 'mark'),
    ({'react': 'lift', 'dy': 4, 'spin': 1}, 'spin'),
    ({'react': 'press', 'mark': 'yes'}, 'mark'),
])
def test_part_reactions_refuse_missing_or_unsafe_parameters(react, words):
    with pytest.raises(Refused) as problem:
        timeline.plan(spec(**react))
    assert words in str(problem.value)


def test_the_keyframe_budget_counts_marks():
    stations = [{'id': 's{}'.format(n), 'x': n * 100, 'y': 0, 'dwell': 0.4, 'react': 'press', 'mark': n < 5}
                for n in range(6)]
    extra = [{'id': 'extra', 'at': 1, 'react': 'press', 'mark': True}]
    with pytest.raises(Refused) as problem:
        timeline.plan({'name': 'trip', 'duration': 30, 'stations': stations, 'parts': extra})
    assert 'budget' in str(problem.value)


def test_back_sets_the_return_stroke_apart_from_the_move_out():
    plan = timeline.plan(spec(react='turn', angle=180, origin=[48, 40], move=1.5, hold=0.5, back=0.4))
    frames = css.keyframes(plan.css)['trip-at-b-part']
    land = arrive(plan, 'b') + 1.5
    assert [stop.at for stop in frames][3:5] == pytest.approx([(land + .5) / .08, (land + .9) / .08], abs=1e-3)
    with pytest.raises(Refused) as problem:
        timeline.plan(spec(react='turn', angle=180, origin=[48, 40], back=0.2))
    assert '3 Hz' in str(problem.value)


def test_into_refuses_a_view_without_the_part_or_with_it_on_a_placed_group(tmp_path):
    import json
    from flat_svg_pictures.app import timeline as use_case
    path = tmp_path / 'trip.json'
    path.write_text(json.dumps(spec(react='press', mark=True)), encoding='utf-8')
    target = tmp_path / 'v.svg'
    plan = timeline.plan(spec())
    markers = '/* timeline:trip begin */ /* timeline:trip end */'
    for body, words in [('<g class="trip-at-b-mark"/>', 'trip-at-b-part'),
                        ('<g class="trip-at-b-part"/>', 'trip-at-b-mark'),
                        ('<g class="trip-at-b-part" transform="translate(1 1)"/><g class="trip-at-b-mark"/>',
                         'transform')]:
        target.write_text(picture(plan, body).replace(plan.css, markers), encoding='utf-8')
        with pytest.raises(Refused) as problem:
            use_case.run(str(path), None, str(target))
        assert words in str(problem.value) and markers in target.read_text(encoding='utf-8')
