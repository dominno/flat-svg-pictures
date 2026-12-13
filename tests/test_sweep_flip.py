"""Two more part reactions for the explainers: `sweep` slides a part back and forth by dx/dy (a lens scanning) and
rests; `flip` mirrors a part left-right about a vertical line through its origin (a sign arm turning on its post)."""
import pytest

from flat_svg_pictures.core import css, look, timeline
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.look_scene import declarations


def spec(**react):
    second = dict({'id': 'b', 'x': 450, 'y': 100, 'dwell': 2.0}, **react)
    return {'name': 'trip', 'duration': 8, 'stations': [
        {'id': 'a', 'x': 50, 'y': 100, 'dwell': 0.8, 'react': 'none'}, second]}


def rule(plan, selector):
    return ' '.join(body for prelude, body in css.blocks(css.strip_comments(plan.css)) if prelude == selector)


def values(plan, name='trip-at-b-part'):
    return [declarations(stop.declarations)['transform'] for stop in css.keyframes(plan.css)[name]]


def test_sweep_slides_out_across_and_back_then_rests_and_its_still_is_the_rest():
    plan = timeline.plan(spec(react='sweep', dx=-8, count=2, move=0.6, mark=True))
    assert values(plan) == ['translate(0px, 0px)', 'translate(0px, 0px)', 'translate(-8px, 0px)',
                            'translate(8px, 0px)', 'translate(0px, 0px)', 'translate(0px, 0px)']
    assert declarations(rule(plan, '.trip-at-b-part'))['transform'] == 'translate(0px, 0px)'


def test_flip_mirrors_about_the_origin_and_holds_until_the_loop_end():
    plan = timeline.plan(spec(react='flip', origin=[48, 29.5], move=0.6))
    rest = 'translate(48px, 29.5px) scale(1, 1) translate(-48px, -29.5px)'
    flipped = 'translate(48px, 29.5px) scale(-1, 1) translate(-48px, -29.5px)'
    assert values(plan) == [rest, rest, flipped, flipped, rest]
    assert css.keyframes(plan.css)['trip-at-b-part'][-2].at == pytest.approx(100 - 0.6 / 8 * 100, abs=1e-3)
    assert declarations(rule(plan, '.trip-at-b-part'))['transform'] == flipped


def test_look_measures_a_flipped_part_where_it_lands():
    plan = timeline.plan(spec(react='flip', origin=[590, 100]))
    text = ('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="200" viewBox="0 0 600 200" role="img" '
            'data-view="t"><title>t</title><style>' + plan.css + '</style>'
            '<g class="trip-at-b-part"><rect x="300" y="80" width="20" height="20" rx="4" fill="#000000"/></g></svg>')
    result = look.measure(text, {'c': '#000000'}, plan=plan)
    assert not result.ok and result.motion['blank_times']  # mirrored about x=590 the only subject leaves the canvas


@pytest.mark.parametrize('react, words', [
    ({'react': 'sweep'}, 'dx'),
    ({'react': 'sweep', 'dx': 4, 'count': -1}, 'count'),
    ({'react': 'sweep', 'dx': 4, 'back': 1}, 'back'),
    ({'react': 'flip'}, 'origin'),
    ({'react': 'flip', 'origin': [1, 1], 'angle': 30}, 'angle'),
])
def test_sweep_and_flip_refuse_missing_or_unsafe_parameters(react, words):
    with pytest.raises(Refused) as problem:
        timeline.plan(spec(**react))
    assert words in str(problem.value)
