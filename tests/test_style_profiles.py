"""The same lint pipeline applies pack switches and limits without branching by style name."""
import json
from dataclasses import asdict

import pytest

from conftest import ROOT, SKILL
from flat_svg_pictures.app import stylepacks
from flat_svg_pictures.core import colors, lint
from helpers import REDUCED, view
from test_stylepack import pack

PALETTE = {'wood': '#c99a62', 'ink': '#ffffff', 'accent': '#d64545'}


def findings(body='', style='', **changes):
    changes.setdefault('family', 'flat')  # Generic pack checks; ink and iso add their own rules.
    return lint.check_files({'p.svg': view(body, style=style)}, PALETTE, pack(**changes))


def rules(body='', style='', **changes):
    return {f.rule for f in findings(body, style, **changes)}


def test_legacy_findings_are_byte_for_byte_identical():
    fixture = json.loads((ROOT / 'tests/fixtures/flat-findings.json').read_text())
    for selected in (None, stylepacks.load()):
        args = () if selected is None else (selected,)
        actual = [asdict(f) for f in lint.check_files(fixture['files'], fixture['tokens'], *args)]
        assert json.dumps(actual, indent=2) == json.dumps(fixture['findings'], indent=2)


def test_every_legacy_example_has_the_same_findings_with_default_and_loaded_flat():
    files = {path.relative_to(ROOT / 'examples').as_posix(): path.read_text()
             for path in (ROOT / 'examples').rglob('*.svg')
             if 'styles' not in path.relative_to(ROOT / 'examples').parts}
    tokens = colors.parse_tokens((SKILL / 'assets/tokens.css').read_text(), 'css')
    assert files
    assert lint.check_files(files, tokens) == lint.check_files(files, tokens, stylepacks.load()) == []


def test_switches_remove_only_the_named_rules_from_legacy_findings():
    fixture = json.loads((ROOT / 'tests/fixtures/flat-findings.json').read_text())
    for rule in {f['rule'] for f in fixture['findings']}:
        selected = pack(family='flat', rules={rule: False})
        actual = [asdict(f) for f in lint.check_files(fixture['files'], fixture['tokens'], selected)]
        assert actual == [f for f in fixture['findings'] if f['rule'] != rule]


def test_root_style_is_optional_but_must_match_when_present():
    good = view('').replace('data-view="test"', 'data-style="sample"')
    bad = good.replace('data-style="sample"', 'data-style="flat"')
    assert lint.check_files({'p.svg': good}, PALETTE, pack()) == []
    found = lint.check_files({'p.svg': bad}, PALETTE, pack())
    assert [f.rule for f in found] == ['style'] and '--style sample' in found[0].message
    assert lint.check_files({'p.svg': bad}, PALETTE, pack(rules={'style': False})) == []


@pytest.mark.parametrize('feature', ['stroke-dasharray', 'mix-blend-mode', 'pathLength'])
@pytest.mark.parametrize('source', ['attribute', 'inline', 'stylesheet'])
def test_feature_permissions_cover_attributes_and_css(feature, source):
    body = '<path {}="2"/>'.format(feature)
    css = ''
    if source == 'inline':
        body = '<path style="{}:2"/>'.format(feature)
    if source == 'stylesheet':
        body, css = '<path class="a"/>', '.a { ' + feature + ':2 }'
    assert rules(body, css) == {'features'}
    assert rules(body, css, allow=[feature]) == set()
    assert rules(body, css, rules={'features': False}) == set()


@pytest.mark.parametrize('body,permission', [
    ('<linearGradient/>', 'gradients'), ('<radialGradient/>', 'gradients'),
    ('<filter><feGaussianBlur/></filter><g filter="url(#f)"/>', 'filters'),
    ('<mask/><g mask="url(#m)"/>', 'masks'), ('<pattern/>', 'patterns'), ('<clipPath/>', 'clip-paths'),
])
def test_element_families_can_be_allowed_individually(body, permission):
    assert 'flat' in rules(body)
    assert rules(body, allow=[permission]) == set()


def test_stroke_permission_requires_a_weight_and_enforces_that_weight():
    body = '<path stroke="#ffffff" stroke-width="2px"/>'
    assert 'stroke' in rules(body, allow=['stroke'])
    assert 'stroke' in rules(body, weights=[2])
    assert rules(body, allow=['stroke'], weights=[2]) == set()
    assert 'stroke' in rules(body, allow=['stroke'], weights=[1])
    assert 'stroke' in rules(body.replace('2px', 'thick'), allow=['stroke'], weights=[2])
    assert rules('<g class="sign">' + body + '</g>') == set()


def test_inherited_and_css_stroke_weights_are_checked():
    body = '<g stroke="#ffffff" stroke-width="2"><path stroke-width="3"/></g>'
    assert 'stroke' in rules(body, allow=['stroke'], weights=[2])
    assert rules(body, allow=['stroke'], weights=[2, 3]) == set()
    assert rules(style='.a {stroke:#ffffff;stroke-width:2}', allow=['stroke'], weights=[2]) == set()
    assert 'stroke' in rules(style='.a {stroke:#ffffff;stroke-width:3}', allow=['stroke'], weights=[2])


def test_translucency_permission():
    body = '<path fill="#c99a62" style="opacity:0.5"/>'
    assert rules(body) == {'opacity'}
    assert rules(body, allow=['translucency']) == set()


def test_palette_roles_accents_and_ink_budget_count_distinct_colours():
    body = '<path fill="#c99a62"/><path fill="#ffffff"/><path fill="#d64545"/>'
    roles = {'ground': ['wood'], 'ink': ['ink'], 'accent': ['accent']}
    assert rules(body, roles=roles, max_accents=1, limits={'max_inks': 3}) == set()
    assert rules(body, roles=roles, max_accents=0, limits={'max_inks': 2}) == {'accents', 'inks'}
    assert 'roles' in rules(body, roles={'ink': ['ink']})
    assert 'roles' in rules(roles={'ink': ['absent']})
    assert rules('<path fill="#fff"/><path fill="rgb(255,255,255)"/>', limits={'max_inks': 1}) == set()
    assert 'inks' in rules(style='.a {fill:#ffffff} .b {stroke:#c99a62}', limits={'max_inks': 1})


@pytest.mark.parametrize('value,expected', [('12', False), ('24px', False), ('11', True), ('25', True),
                                           ('2em', True)])
def test_text_size_bounds_in_attributes_inline_and_css(value, expected):
    limits = {'min_text_px': 12, 'max_text_px': 24}
    for body, css in [('<g class="captions"><text font-size="{}">t</text></g>'.format(value), ''),
                      ('<g class="captions"><text style="font-size:{}">t</text></g>'.format(value), ''),
                      ('<g class="captions"><text>t</text></g>', 'text {font-size:' + value + '}')]:
        assert ('text-size' in rules(body, css, limits=limits)) == expected


def test_motion_rate_and_budgets_are_taken_from_pack_data():
    css = ('.a { animation:k 1s ease infinite } @keyframes k {0% {opacity:0} 50% {opacity:1} '
           '100% {opacity:0}} ' + REDUCED)
    assert rules(style=css) == set()
    found = findings(style=css, limits={'max_motion_hz': 1, 'max_stops': 2})
    assert {f.rule for f in found} == {'rate', 'budget'}
    assert 'faster than 1 Hz' in next(f.message for f in found if f.rule == 'rate')
    assert rules(style=css.replace('1s', '0.2s'), limits={'max_motion_hz': 10}) == set()
    assert 'budget' in rules(style=css + '@keyframes j {from {opacity:0} to {opacity:1}}',
                             limits={'max_keyframes': 1})
