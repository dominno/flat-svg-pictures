"""The pure rules behind scale-check, timeline, sheet and digest."""
import json

import pytest

from flat_svg_pictures.core import css, digest, lint, scale, sheet, svg, timeline
from flat_svg_pictures.core.errors import Refused

VIEW = '''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200" viewBox="0 0 400 200" role="img">
<title>v</title>
<g id="a" data-class="robot" data-s="0.8" transform="translate(10 150) scale(0.8)"><rect/></g>
<g id="b" data-class="robot" data-s="0.8" transform="translate(200 150) scale(0.8)"><rect/></g>
<g id="c" data-class="crate" data-s="0.5" transform="translate(300 150) scale(0.5)"><rect/></g>
</svg>'''


def test_one_scale_per_class_passes():
    report = scale.check(svg.parse(VIEW))
    assert report.findings == [] and report.classes == {'crate': [0.5], 'robot': [0.8, 0.8]}


@pytest.mark.parametrize('change,words', [
    (('id="b" data-class="robot" data-s="0.8" transform="translate(200 150) scale(0.8)"',
      'id="b" data-class="robot" data-s="0.6" transform="translate(200 150) scale(0.6)"'), 'robot is drawn at'),
    (('data-s="0.5" transform="translate(300 150) scale(0.5)"', 'data-s="0.5" transform="translate(300 150)"'),
     'scale 1'),
    (('id="c" data-class="crate" data-s="0.5"', 'id="c" data-class="crate"'), 'data-s'),
])
def test_scale_findings(change, words):
    report = scale.check(svg.parse(VIEW.replace(*change)))
    assert any(words in finding.message for finding in report.findings)


def test_a_view_without_marks_never_passes_silently():
    report = scale.check(svg.parse('<svg><title>t</title><rect/></svg>'))
    assert [finding.rule for finding in report.findings] == ['marks']


SPEC = {'name': 'trip', 'duration': 10, 'stations': [
    {'id': 'in', 'x': 100, 'y': 150, 'dwell': 1.0, 'react': 'pulse'},
    {'id': 'sort', 'x': 300, 'y': 150, 'dwell': 1.0, 'react': 'bob'},
    {'id': 'out', 'x': 500, 'y': 150, 'dwell': 1.0, 'react': 'appear'}]}


def test_arrival_times_follow_the_distance_between_stations():
    plan = timeline.plan(SPEC)
    arrive = {stop.id: stop.arrive for stop in plan.arrivals}
    assert arrive['in'] == pytest.approx(0.4)
    # 10 s loop, start 0.4, end 9.5, three dwells of 1 s: 6.1 s of travel over two equal legs.
    assert arrive['sort'] == pytest.approx(1.4 + 3.05) and arrive['out'] == pytest.approx(5.45 + 3.05)


def test_the_travel_keyframes_loop_seamlessly_within_the_budget():
    plan = timeline.plan(SPEC)
    travel = css.keyframes(plan.css)['trip-travel']
    assert travel[0].declarations == travel[-1].declarations and 'opacity: 0' in travel[0].declarations
    assert [stop.at for stop in travel] == sorted({stop.at for stop in travel})
    assert len(travel) <= 16 and travel[-1].at == 100


def test_the_generated_motion_passes_the_lint():
    plan = timeline.plan(SPEC)
    picture = ('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="200" viewBox="0 0 600 200" role="img">'
               '<title>t</title><style>' + plan.css + '</style>'
               '<g class="trip-token"><rect width="10" height="10" rx="5" fill="#c8a165"/></g></svg>')
    assert lint.check_files({'v.svg': picture}, {'c': '#c8a165'}) == []


def test_the_still_pose_shows_the_token_at_a_station():
    plan = timeline.plan(dict(SPEC, still_at='sort'))
    assert '.trip-token { transform: translate(300px, 150px)' in plan.css


@pytest.mark.parametrize('change', [
    {'name': 'Trip'}, {'duration': 1}, {'stations': SPEC['stations'][:1]},
    {'stations': [dict(SPEC['stations'][0], id='s{}'.format(n), x=n * 50) for n in range(7)]},
    {'stations': [SPEC['stations'][0], dict(SPEC['stations'][0])]},
    {'stations': [SPEC['stations'][0], dict(SPEC['stations'][1], react='spin')]},
    {'stations': [dict(SPEC['stations'][0], dwell=0.1), SPEC['stations'][1]]},
    {'duration': 3.2}, {'fade': 0.1}, {'end': 9.9}, {'still_at': 'nowhere'},
    {'stations': [SPEC['stations'][0], dict(SPEC['stations'][1], x=100)]},
])
def test_the_timeline_refuses_a_bad_spec(change):
    with pytest.raises(Refused):
        timeline.plan(dict(SPEC, **change))


def test_splice_replaces_only_the_marked_block():
    document = '<style>.a{}\n/* timeline:trip begin */old/* timeline:trip end */\n.b{}</style>'
    spliced = timeline.splice(document, 'trip', '/* timeline:trip begin */new/* timeline:trip end */')
    assert spliced == '<style>.a{}\n/* timeline:trip begin */new/* timeline:trip end */\n.b{}</style>'
    with pytest.raises(Refused):
        timeline.splice('<style></style>', 'trip', 'x')


def test_the_contact_sheet_shows_each_picture_at_1x_and_2x():
    cards = [sheet.Card('b.svg', 'b', 40, 20, ''), sheet.Card('a<b.svg', 'a<b', 10, 10, 'note')]
    html = sheet.render('Objects', cards)
    assert html.index('<figcaption>a&lt;b ') < html.index('<figcaption>b ')
    assert 'width="80" height="40"' in html and 'width="40" height="20"' in html and 'src="a%3Cb.svg"' in html


def test_digest_reports_current_stale_changed_and_missing():
    files = {'a.svg': b'<svg/>', 'b.svg': b'<svg></svg>'}
    inputs = {'../tokens.css': b'--a: #fff;'}
    manifest = digest.build(files, inputs, '2026-01-01T00:00:00Z')
    assert json.loads(json.dumps(manifest)) == manifest
    assert digest.compare(manifest, files, inputs).status == 'CURRENT'
    assert digest.compare(manifest, files, {'../tokens.css': b'--a: #000;'}).status == 'STALE'
    assert digest.compare(manifest, dict(files, **{'a.svg': b'<svg />'}), inputs).status == 'CHANGED'
    report = digest.compare(manifest, {'a.svg': b'<svg/>'}, inputs)
    assert report.status == 'MISSING' and report.missing == ['b.svg']


def test_digest_refuses_a_broken_manifest():
    with pytest.raises(Refused):
        digest.read('{"files": 3}')
