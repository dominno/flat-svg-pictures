"""Print plates: source contracts, displaced geometry, overprint counts and knockout intersections."""
from dataclasses import replace

import pytest

from conftest import SKILL
from flat_svg_pictures.core import lint, plate_geometry as geometry, stylepack, svg
from flat_svg_pictures.core.errors import Refused
from helpers import view

PALETTE = {'a': '#ff8080', 'b': '#8080ff', 'alias': '#ff8080', 'c': '#80ff80', 'paper-tone': '#d8d1c3'}
PRINT = stylepack.parse((SKILL / 'styles/_test-print/pack.json').read_text())
RECT = '<rect x="10" y="10" width="40" height="40"/>'


def plate(ink='a', offset='1 0', body=RECT, extra=''):
    return ('<g class="plate" data-ink="{}" transform="translate({})" fill="{}" '
            'style="mix-blend-mode:multiply" {}>{}</g>'.format(ink, offset, PALETTE[ink], extra, body))


def findings(body, pack=PRINT, style=''):
    return lint.check_files({'print.svg': view(body, style=style)}, PALETTE, pack)


def rules(body, **kwargs):
    return {f.rule for f in findings(body, **kwargs)}


def test_two_overprinted_inks_and_paper_are_valid():
    paper = '<g class="paper" fill="#d8d1c3"><circle cx="5" cy="5" r="1"/></g>'
    assert findings(paper + plate() + plate('b', '-1 0')) == []


@pytest.mark.parametrize('offset', ['', '0 0', '0.1 0', '2.1 0', '2 2', 'NaN 1', '1e999 0'])
def test_missing_zero_invalid_and_out_of_range_registration(offset):
    assert 'registration' in rules(plate(offset=offset))


@pytest.mark.parametrize('offset', ['0.5 0', '0 -2', '0.3 0.4', '-1,-1'])
def test_registration_magnitude_including_boundaries(offset):
    assert findings(plate(offset=offset)) == []


def test_missing_transform_and_css_transform_are_not_registration():
    assert 'registration' in rules(plate().replace(' transform="translate(1 0)"', ''))
    assert 'plates-per-area' in rules(plate().replace('multiply', 'multiply;transform:translate(1px)'))
    assert 'plates-per-area' in rules(plate(), style='.plate { transform:translate(1px) }')


def test_ink_budget_counts_plate_colours_and_rejects_duplicate_or_unknown_ink():
    assert 'inks' in rules(plate() + plate('b') + plate('c'))
    assert 'inks' in rules(plate() + plate('alias'))
    assert 'inks' in rules(plate().replace('data-ink="a"', 'data-ink="absent"'))
    assert 'inks' in rules(plate().replace('fill="#ff8080"', 'fill="#8080ff"'))
    assert 'inks' in rules(plate(body=RECT.replace('/>', ' fill="#8080ff"/>')))
    assert 'inks' in rules(RECT)
    assert 'inks' in rules(plate().replace('mix-blend-mode:multiply', 'mix-blend-mode:screen'))


def test_three_overlaps_are_counted_per_plate_not_per_shape():
    three = replace(PRINT, limits=replace(PRINT.limits, max_inks=3))
    assert rules(plate() + plate('b') + plate('c'), pack=three) == {'plates-per-area'}
    assert findings(plate(body=RECT * 3) + plate('b')) == []
    assert findings(plate() + plate('b') + plate('c', body=RECT.replace('x="10"', 'x="100"')), three) == []


def test_polygon_membership_not_just_bounding_box_is_used():
    three = replace(PRINT, limits=replace(PRINT.limits, max_inks=3))
    left = '<polygon points="0,0 40,0 0,40"/>'
    right = '<polygon points="40,40 40,20 20,40"/>'
    assert findings(plate(body=left) + plate('b', body=right) + plate('c', body=left), three) == []


def test_knockout_must_clear_all_earlier_plates_after_registration():
    assert rules(plate() + plate('b', extra='data-knockout="true"')) == {'knockout'}
    # The unshifted edges touch at x=50, but registration closes the intended gap.
    shifted = RECT.replace('x="10"', 'x="50"')
    assert 'knockout' in rules(plate() + plate('b', '-1 0', shifted, 'data-knockout="true"'))
    assert findings(plate() + plate('b', '1 0', shifted, 'data-knockout="true"')) == []
    assert 'knockout' in rules(plate(extra='data-knockout="yes"'))


@pytest.mark.parametrize('body', ['<path d="M0 0L10 0L10 10Z"/>', '<use href="#shape"/>',
                                 '<polygon points="0,0 10,0 5,2 10,10 0,10"/>',
                                 '<polygon points="0,0 10,NaN 5,2"/>',
                                 '<g transform="scale(2)">' + RECT + '</g>',
                                 RECT.replace('/>', ' opacity="0.5"/>')])
def test_uninspectable_geometry_has_a_finding(body):
    assert 'plates-per-area' in rules(plate(body=body))


def test_rule_switches_and_flat_family_are_independent():
    body = plate() + plate('b', extra='data-knockout="true"')
    assert findings(body, replace(PRINT, rules=stylepack.FrozenMap((('knockout', False), ('radius', False))))) == []
    flat_rules = {f.rule for f in lint.check_files({'p.svg': view(body)}, PALETTE)}
    assert not flat_rules & {'registration', 'plates-per-area', 'knockout'}


@pytest.mark.parametrize('bounds', [(0, 2), (True, 2), (1, float('inf')), (2, 1), ('1', 2)])
def test_pack_registration_limits_are_strict(bounds):
    import json
    data = dict(slug='print', title='Print', family='print', summary='Two inks.',
                limits=dict(min_registration_px=bounds[0], max_registration_px=bounds[1]))
    with pytest.raises(Refused, match='registration'):
        stylepack.parse(json.dumps(data))


def test_geometry_checks_positive_area_instead_of_touching_edges():
    def shape(points):
        return geometry.polygon(svg.parse('<polygon points="{}"/>'.format(points)), (0, 0))
    first = shape('0,0 10,0 10,10 0,10')
    assert geometry.overlaps(first, first)
    assert not geometry.overlaps(first, shape('10,0 20,0 20,10 10,10'))
    assert geometry.overlaps(first, shape('9.999,0 20,0 20,10 9.999,10'))
    with pytest.raises(Refused):
        shape('0,0 10,10 10,0 0,10')


def test_repeated_polygon_endpoint_does_not_hide_triple_coverage():
    body = '<polygon points="10,10 50,10 50,50 10,50 10,10"/>'
    three = replace(PRINT, limits=replace(PRINT.limits, max_inks=3))
    assert rules(plate(body=body) + plate('b', body=body) + plate('c', body=body), pack=three) == {'plates-per-area'}


def test_inline_paint_is_valid_and_inherited_none_does_not_paint():
    body = RECT.replace('/>', ' style="fill:#ff8080"/>')
    assert findings(plate(body=body)) == []
    body = '<g fill="none">' + RECT + '</g><circle cx="100" cy="100" r="3"/>'
    assert findings(plate(body=body) + plate('b', extra='data-knockout="true"')) == []


def test_dots_and_rounded_rects_have_conservative_knockout_proxies():
    dot = '<circle cx="20" cy="20" r="10"/>'
    ellipse = '<ellipse cx="20" cy="20" rx="8" ry="6"/>'
    assert findings(plate(body=dot)) == []
    assert rules(plate(body=dot) + plate('b', body=ellipse, extra='data-knockout="true"')) == {'knockout'}
    rounded = RECT.replace('/>', ' rx="8"/>')
    assert rules(plate(body=rounded) + plate('b', extra='data-knockout="true"')) == {'knockout'}


def test_coverage_work_is_bounded_and_alpha_ink_is_refused():
    assert 'plates-per-area' in rules(plate(body=RECT * 513))
    assert 'plates-per-area' in rules(plate() * 33)
    palette = dict(PALETTE, a='#ff808080')
    body = plate().replace('#ff8080', '#ff808080')
    found = lint.check_files({'p.svg': view(body)}, palette, PRINT)
    assert 'inks' in {f.rule for f in found}


def test_root_transforms_and_hidden_plates_cannot_bypass_geometry():
    body = view(plate()).replace('role="img"', 'role="img" transform="translate(10 0)"')
    assert 'registration' in {f.rule for f in lint.check_files({'p.svg': body}, PALETTE, PRINT)}
    body = view(plate()).replace('role="img"', 'role="img" opacity="0"')
    assert 'plates-per-area' in {f.rule for f in lint.check_files({'p.svg': body}, PALETTE, PRINT)}


def test_blend_must_be_real_inline_css_and_only_on_the_plate_group():
    body = plate().replace('style="mix-blend-mode:multiply"', 'mix-blend-mode="multiply"')
    assert 'inks' in rules(body)
    body = RECT.replace('/>', ' style="mix-blend-mode:screen"/>')
    assert 'inks' in rules(plate(body=body))
