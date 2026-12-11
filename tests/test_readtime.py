"""Caption holds use emitted timeline opacity stops, not station dwells or fades."""
import json

import pytest

from flat_svg_pictures.app import stylepacks
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core import lint, stylepack, timeline
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.port import files
from helpers import REDUCED, TOKENS, view
from test_files_port import FakeFiles
from test_stylepack import pack
from test_timeline_command import SPEC

BODY = '<g class="captions"><text id="status" class="reveal">Ready to move now</text></g>'
STOPS = '0% {opacity:0} 10% {opacity:1} 60% {opacity:1} 70%, 100% {opacity:0}'


def stylesheet(duration=4, stops=STOPS, selector='.reveal'):
    return ('{} {{animation:caption {}s ease-in-out infinite}} @keyframes caption {{ {} }} '.format(
        selector, duration, stops) + REDUCED)


def findings(body=BODY, style=None, selected=stylepack.FLAT):
    document = view(body, style=stylesheet() if style is None else style)
    return [f for f in lint.check_files({'caption.svg': document}, {}, selected) if f.rule == 'readtime']


def test_reading_defaults_and_exact_boundary():
    selected = pack()
    assert selected.read_rate == stylepack.FLAT.read_rate == 3
    assert selected.read_pad == stylepack.FLAT.read_pad == 0.6
    # Four words need 1.9333 s. The opaque plateau is half the period; fades are excluded.
    assert findings() == []
    found = findings(style=stylesheet(3.6))
    assert len(found) == 1
    assert found[0].path == 'caption.svg' and found[0].line == 1 and found[0].level == 'error'
    assert found[0].message == 'caption status: hold 1.80 s; required 1.93 s; shortfall 0.13 s'
    two = BODY.replace('Ready to move now', 'Ready now')
    assert findings(two, stylesheet(3.6)) == []  # exactly the 1.8 s minimum
    assert 'shortfall 0.05 s' in findings(two, stylesheet(3.5))[0].message


def test_rate_and_pad_come_from_selected_pack_with_a_fixed_minimum():
    assert findings(selected=pack(read_rate=2, read_pad=0.5))[0].message.endswith('shortfall 0.50 s')
    assert findings(selected=pack(read_rate=4, read_pad=1)) == []
    assert findings(selected=pack(read_rate=100, read_pad=0)) == []
    assert 'required 1.80 s' in findings(style=stylesheet(3), selected=pack(read_rate=100, read_pad=0))[0].message
    assert not findings(selected=pack(read_rate=0.1, rules={'readtime': False}))


@pytest.mark.parametrize('key,value', [
    ('read_rate', 0), ('read_rate', -1), ('read_pad', -0.1),
    *[(key, value) for key in ('read_rate', 'read_pad')
      for value in (True, False, None, '3', [], {}, float('nan'), float('inf'), -float('inf'), 10**400)],
])
def test_bad_pack_reading_values_name_the_key(key, value):
    with pytest.raises(Refused, match=key):
        pack(**{key: value})


def test_static_and_unrevealed_captions_are_skipped():
    for style in ('', REDUCED, '.reveal {opacity:0}',
                  stylesheet(stops='from {transform:scale(1)} to {transform:scale(2)}'),
                  stylesheet(stops='from {opacity:1} to {opacity:1}'),
                  stylesheet(stops='from {opacity:0} to {opacity:0}')):
        assert findings(style=style) == []
    assert findings('<g class="captions"><text id="status">Always here</text></g>', stylesheet(1)) == []
    assert findings('<text id="status" class="reveal">Outside captions</text>', stylesheet(1)) == []
    assert findings(BODY.replace('Ready to move now', ' \n '), stylesheet(1)) == []


def test_generated_plan_uses_appear_hold_until_end_rather_than_station_dwell():
    plan = timeline.plan(SPEC)
    caption = BODY.replace('reveal', 'trip-at-b')  # SPEC uses name trip and an appear reaction at b.
    assert plan.name == 'trip'
    found = findings(caption, plan.css)
    assert len(found) == 1
    # Arrival is 6.7 s; fully visible at 7.05 s, fade-out starts at 7.5 s, a 0.45 s hold.
    assert found[0].message == 'caption status: hold 0.45 s; required 1.93 s; shortfall 1.48 s'
    longer = timeline.plan(dict(SPEC, stations=[SPEC['stations'][0], dict(SPEC['stations'][1], dwell=3)]))
    assert findings(caption, longer.css) == []
    assert longer.css == timeline.plan(dict(SPEC, stations=[SPEC['stations'][0],
                                                           dict(SPEC['stations'][1], dwell=3)])).css


@pytest.mark.parametrize('selector', ['#status', '.captions .reveal', 'g.captions > text.reveal',
                                      '.unrelated, #status', 'text#status.reveal'])
def test_caption_selectors_are_matched_without_unrelated_class_false_positives(selector):
    assert len(findings(style=stylesheet(3, selector=selector))) == 1
    assert findings(style=stylesheet(3, selector=selector.replace('status', 'other').replace('reveal', 'other'))) == []


def test_caption_wrappers_and_text_spans_are_counted():
    body = ('<g class="reveal"><g class="captions"><text id="wrapped">Ready '
            '<tspan>to move</tspan> now</text></g></g>')
    found = findings(body, stylesheet(3.6))
    assert found[0].message.startswith('caption wrapped: hold 1.80 s; required 1.93 s')
    assert findings(body, stylesheet()) == []
    assert len(findings(BODY.replace('id="status"', ''), stylesheet(3))) == 1


def test_entity_whitespace_and_punctuation_word_count():
    body = BODY.replace('Ready to move now', 'Go&#xA0;now &amp; wait, please!')
    assert 'required 1.93 s' in findings(body, stylesheet(3.6))[0].message


def test_disjoint_reveals_are_not_added_and_every_hold_must_pass():
    stops = ('0% {opacity:0} 10%, 40% {opacity:1} 50% {opacity:0} '
             '60%, 70% {opacity:1} 80%, 100% {opacity:0}')
    found = findings(style=stylesheet(10, stops))
    assert len(found) == 1 and 'hold 1.00 s' in found[0].message
    assert findings(style=stylesheet(20, stops)) == []


def test_opaque_stops_merge_even_when_other_properties_change():
    stops = ('0% {opacity:0} 10% {opacity:1; transform:scale(1)} '
             '40% {opacity:1; transform:scale(2)} 60% {opacity:1} 100% {opacity:0}')
    assert findings(style=stylesheet(4, stops)) == []
    # Stops without an opacity declaration do not interrupt its interpolated plateau.
    assert findings(style=stylesheet(4, stops.replace('opacity:1; transform:scale(2)', 'transform:scale(2)'))) == []


@pytest.mark.parametrize('stops', ['0%, 100% {opacity:0} 50% {opacity:1}',
                                   '0%, 100% {opacity:0} 20%, 60% {opacity:.5}'])
def test_a_fade_peak_or_translucent_plateau_has_zero_fully_visible_hold(stops):
    assert 'hold 0.00 s' in findings(style=stylesheet(10, stops))[0].message


def test_nested_reactions_need_a_shared_fully_opaque_hold():
    body = BODY.replace('<g class="captions">', '<g class="captions outer">')
    outer = stylesheet(10, '0% {opacity:0} 50%, 90% {opacity:1} 100% {opacity:0}', '.outer')
    outer = outer.replace('caption', 'outer')
    # Each track holds 4+ seconds, but their overlap is only 1 second.
    found = findings(body, stylesheet(10) + outer)
    assert len(found) == 1 and 'hold 1.00 s' in found[0].message
    assert findings(body, stylesheet(10) + outer.replace('50%', '40%')) == []


def test_cli_uses_pack_values_and_reports_readtime_in_text_and_json(capsys):
    profile = json.dumps(dict(slug='sample', title='Sample', family='flat', summary='A reading profile.',
                              read_rate=2, read_pad=0.5))
    fake = FakeFiles({stylepacks.STYLES + '/sample/pack.json': profile,
                      '/svg/p.svg': view(BODY, style=stylesheet())})
    for suffix in ([], ['--json']):
        with files.use.bound(fake):
            assert main(['lint', '/svg', '--tokens', TOKENS, '--style', 'sample'] + suffix) == 1
        output = capsys.readouterr().out
        if suffix:
            result = json.loads(output)
            assert not result['ok'] and result['errors'] == 1
            assert result['findings'][0]['rule'] == 'readtime'
            output = result['findings'][0]['message']
        assert 'caption status: hold 2.00 s; required 2.50 s; shortfall 0.50 s' in output
    assert main(['lint', '--explain', 'readtime', '--json']) == 0
    assert json.loads(capsys.readouterr().out)['pitfalls'][0]['id'] == 'readtime'
