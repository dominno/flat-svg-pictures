"""Camera timing, reciprocal zoom, grammar and atomic timeline composition."""
import json
import re
from dataclasses import FrozenInstanceError

import pytest

from flat_svg_pictures.app import timeline as usecase
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core import camera, css, lint, stylepack, timeline
from flat_svg_pictures.core.errors import Refused
from helpers import view
from test_stylepack import pack
from test_timeline_command import SPEC as TRAVEL

KEYS = [{'t': 0, 'x': 0, 'y': 0, 'zoom': 1}, {'t': 4, 'x': -80, 'y': -20, 'zoom': 2}]
SPEC = {'name': 'look', 'duration': 4, 'camera': KEYS}
BODY = '<g class="look-camera"><circle r="20" fill="#fff"/></g><g class="look-screen captions"><text>Detail</text></g>'


def camera_findings(body=BODY, style=None, **options):
    options.setdefault('camera', {move: 'Our expression.' for move in camera.MOVES})
    options.setdefault('family', 'flat')
    return [f for f in lint.check_files({'v.svg': view(body, style=style or timeline.plan(SPEC).css)},
                                      {'ink': '#ffffff'}, pack(**options)) if f.rule == 'camera']


def test_camera_uses_harmonic_midpoint_and_bounded_eased_stops():
    plan = timeline.plan(SPEC)
    stops = css.keyframes(plan.css)['look-camera']
    assert plan.arrivals == [] and plan.stops == 0
    assert 2 < len(stops) <= 16
    middle = next(stop for stop in stops if stop.at == 50)
    assert 'translate(-40px, -10px)' in middle.declarations
    assert float(re.search(r'scale\((.*?)\)', middle.declarations)[1]) == pytest.approx(4 / 3)
    assert 'cubic-bezier' in middle.declarations and css.has_reduced_motion(plan.css)
    assert 'transform-origin: 0 0' in plan.css and '4s ease-in-out both' in plan.css
    assert 'infinite' not in plan.css
    assert plan.css == timeline.plan(json.loads(json.dumps(SPEC))).css
    assert lint.check_files({'v.svg': view(BODY, style=plan.css)}, {'ink': '#ffffff'}) == []


def test_camera_composes_with_travel_and_drawing_and_counts_all_blocks():
    spec = dict(TRAVEL, camera=KEYS, draw=[{'id': 'rim', 't0': 0, 'd': 1}])
    plan = timeline.plan(spec)
    original = timeline.plan(TRAVEL)
    assert plan.arrivals == original.arrivals and plan.stops == original.stops
    assert set(css.keyframes(original.css)) < set(css.keyframes(plan.css))
    assert len(css.keyframes(plan.css)) == len(css.keyframes(original.css)) + 2
    rows = [{'id': 'p{}'.format(i), 't0': i / 2, 'd': 0.4} for i in range(12)]
    with pytest.raises(Refused, match='budget'):
        timeline.plan(dict(SPEC, duration=8, draw=rows))


@pytest.mark.parametrize('rows', [None, [], {}, [None], [{'t': 0, 'x': 0, 'y': 0}],
    [dict(KEYS[0], unknown=1)], [dict(KEYS[0], zoom=0)], [dict(KEYS[0], zoom=-1)],
    [dict(KEYS[0], t=True)], [dict(KEYS[0], x='2')], [dict(KEYS[0], x=float('nan'))],
    [dict(KEYS[0], zoom=float('inf'))], [dict(KEYS[0], t=-1)], [dict(KEYS[0], t=5)],
    [dict(KEYS[0], zoom=1e300)], [dict(KEYS[0], x=10 ** 400)],
    [KEYS[0], KEYS[0]], [KEYS[1], KEYS[0]], [KEYS[0], dict(KEYS[1], t=0.1)],
    [dict(KEYS[0], move='swoop')], [dict(KEYS[0], move=[])],
    [KEYS[0], dict(KEYS[1], move='pan')],
    [dict(t=i / 4, x=i, y=0, zoom=1) for i in range(17)]])
def test_invalid_camera_keys_are_refused(rows):
    with pytest.raises(Refused, match='camera'):
        timeline.plan(dict(SPEC, camera=rows))


def test_boundary_holds_and_all_input_keys_share_the_stop_budget():
    keys = [dict(t=i / 3 + 0.1, x=i, y=0, zoom=1) for i in range(16)]
    with pytest.raises(Refused, match='stop limit'):
        timeline.plan(dict(SPEC, duration=8, camera=keys))
    keys = [dict(t=i, x=i, y=0, zoom=1 + i % 2) for i in range(16)]
    stops = css.keyframes(timeline.plan(dict(SPEC, duration=15, camera=keys)).css)['look-camera']
    assert len(stops) == 16
    plan = timeline.plan(dict(SPEC, camera=[dict(KEYS[1], t=2)]))
    assert [s.at for s in css.keyframes(plan.css)['look-camera']] == [0, 50, 100]


def test_short_boundary_holds_and_nearly_equal_zooms_do_not_add_motion():
    keys = [dict(KEYS[0], t=0.1), dict(KEYS[1], t=3.9)]
    plan = timeline.plan(dict(SPEC, camera=keys))
    assert lint.check_files({'v.svg': view(BODY, style=plan.css)}, {'ink': '#ffffff'}) == []
    tiny = timeline.plan(dict(SPEC, camera=[KEYS[0], dict(KEYS[0], t=4, zoom=1 + 1e-14)]))
    assert 'nan' not in tiny.css and 'inf' not in tiny.css
    held = timeline.plan(dict(SPEC, camera=[dict(KEYS[0], t=3.9)]))
    assert lint.check_files({'v.svg': view(BODY, style=held.css)}, {'ink': '#ffffff'}) == []


def test_fractional_duration_round_trips_through_css_metadata():
    duration = 3.3333333333333335
    plan = timeline.plan(dict(SPEC, duration=duration, camera=[KEYS[0], dict(KEYS[1], t=duration)]))
    assert lint.check_files({'v.svg': view(BODY, style=plan.css)}, {'ink': '#ffffff'}) == []


def test_move_vocabulary_includes_path_following_and_returns():
    keys = camera.parse([dict(t=0, x=0, y=0, zoom=1), dict(t=1, x=0, y=0, zoom=2),
                         dict(t=2, x=10, y=0, zoom=2), dict(t=3, x=20, y=10, zoom=2, move='ride'),
                         dict(t=4, x=0, y=0, zoom=2), dict(t=5, x=0, y=0, zoom=1)], 6)
    assert camera.moves(keys) == ('push', 'pan', 'ride', 'return', 'full-view')
    assert camera.moves(camera.parse([dict(KEYS[0], move='hold')], 4)) == ('hold',)
    assert camera.moves(camera.parse([dict(KEYS[1], t=0), dict(KEYS[0], t=4, zoom=1.5)], 4)) == ('pull', 'pan')


def test_pack_permissions_and_explain_expressions_are_immutable(capsys):
    selected = pack(camera={'hold': 'Pause to read.'})
    with pytest.raises(TypeError):
        selected.camera['push'] = 'Changed.'
    with pytest.raises(FrozenInstanceError):
        selected.camera = {}
    for data in ([], {'orbit': 'Circle.'}, {'hold': ''}, {'hold': True}, {'hold': 'Two\nlines'}):
        with pytest.raises(Refused, match='camera'):
            pack(camera=data)
    assert main(['lint', '--explain', 'camera', '--json']) == 0
    result = json.loads(capsys.readouterr().out)
    assert result['camera'] == dict(stylepack.FLAT.camera)
    assert main(['lint', '--explain', 'camera']) == 0
    assert 'push: Bring one detail forward' in capsys.readouterr().out
    assert {f.message.split()[0] for f in camera_findings(camera={})} == {'pan', 'push'}
    assert camera_findings(rules={'camera': False}, camera={}) == []


@pytest.mark.parametrize('body,word', [
    ('<g class="look-camera captions"><text>t</text></g><g class="look-screen"/>', 'outside'),
    ('<g class="look-camera"><g class="ui"/></g><g class="look-screen"/>', 'outside'),
    ('<g class="look-camera"><g class="look-screen"/></g>', 'outside'),
    ('<g class="look-screen"><g class="look-camera"/></g>', 'separate'),
    ('<g class="look-camera"/>', 'screen'),
    ('<g class="look-screen"/>', 'world'),
    (BODY + '<g class="look-camera"/>', 'world')])
def test_screen_content_stays_outside_the_world(body, word):
    assert any(word in f.message for f in camera_findings(body))


def test_lint_checks_generated_and_handwritten_camera_css():
    text = timeline.plan(SPEC).css
    assert any('metadata' in f.message for f in camera_findings(style=text.replace('scale(2)', 'scale(3)')))
    assert any('metadata' in f.message for f in camera_findings(style=text.replace('"t":0.0', '"t":false')))
    manual = ('.look-camera {animation: k 4s ease both} @keyframes k {'
              'from {transform: translate(0px, 0px) scale(1)} to {transform: translate(0px, 0px) scale(2)}}')
    assert any('push move' in f.message for f in camera_findings(style=manual, camera={}))
    assert any('push move' in f.message for f in camera_findings(
        body=BODY.replace('class="look-camera"', 'id="world" class="look-camera"'),
        style=manual.replace('.look-camera {', '#world {'), camera={}))
    assert any('stops' in f.message for f in camera_findings(limits={'max_stops': 2}))


@pytest.mark.parametrize('source', ['attribute', 'inline', 'stylesheet'])
def test_ink_strokes_keep_their_width_with_non_inherited_vector_effect(source):
    attrs, style = '', timeline.plan(SPEC).css
    if source == 'attribute':
        attrs = ' vector-effect="non-scaling-stroke"'
    elif source == 'inline':
        attrs = ' style="vector-effect:non-scaling-stroke"'
    else:
        style += '.look-camera path {stroke:#fff;vector-effect:non-scaling-stroke}'
    body = ('<g class="look-camera" stroke="#fff" vector-effect="non-scaling-stroke">'
            '<path fill="none"' + attrs + '/></g><g class="look-screen"/>')
    assert camera_findings(body, style, family='ink', allow=['stroke'], weights=[1]) == []
    broken = body.replace(attrs, '') if attrs else body
    broken_css = style.replace('vector-effect:non-scaling-stroke', 'vector-effect:none')
    assert any('non-scaling-stroke' in f.message for f in camera_findings(
        broken, broken_css, family='ink', allow=['stroke'], weights=[1]))
    # Flat drawings retain their existing stroke rules without an extra camera ink rule.
    assert camera_findings(broken, broken_css) == []


def test_into_is_atomic_and_idempotent_and_css_only_is_available(tmp_path):
    spec, target = tmp_path / 'look.json', tmp_path / 'look.svg'
    spec.write_text(json.dumps(SPEC))
    markers = '/* timeline:look begin */ /* timeline:look end */'
    source = view(BODY, style=markers)
    target.write_text(source)
    result = usecase.run(str(spec), None, str(target))
    assert result.written == str(target)
    first = target.read_bytes()
    usecase.run(str(spec), None, str(target))
    assert target.read_bytes() == first
    for body in ('', '<g class="look-camera captions"><text>t</text></g>'):
        invalid = view(body, style=markers)
        target.write_text(invalid)
        with pytest.raises(Refused, match='camera'):
            usecase.run(str(spec), None, str(target))
        assert target.read_text() == invalid
    out = tmp_path / 'camera.css'
    usecase.run(str(spec), str(out), None)
    assert out.read_text() == result.css + '\n'
