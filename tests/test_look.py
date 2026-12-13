"""Look measurements use SVG geometry, token RGB and installed timeline evidence."""
from dataclasses import replace

import pytest
from flat_svg_pictures.core import look, timeline
from flat_svg_pictures.core.look_geometry import bounds, path, transform, apply
from flat_svg_pictures.core.stylepack import FLAT
from helpers import view

PALETTE = {'dark': '#000000', 'light': '#ffffff', 'close': '#010101', 'ground': '#888888'}
BOX = '<rect x="20" y="20" width="40" height="40" fill="#000000"/>'


def measured(body=BOX, style='', pack=FLAT, plan=None):
    return look.measure(view(body, 100, 100, style), PALETTE, pack, plan)


def values(result):
    return {measure.name: measure for measure in result.measures}


def spec(react='none'):
    return {'name': 'trip', 'duration': 8, 'stations': [
        {'id': 'a', 'x': 20, 'y': 20, 'dwell': .7, 'react': react},
        {'id': 'b', 'x': 60, 'y': 20, 'dwell': .7, 'react': react}]}


def test_cie76_reference_colours_and_identical_values():
    assert look.delta_e('#000000', '#ffffff') == pytest.approx(100, abs=.001)
    assert look.lab('#ff0000') == pytest.approx((53.2408, 80.0925, 67.2032), abs=.001)
    assert look.delta_e('#123456', '#123456') == 0


def test_coverage_margin_and_ground_exclusions():
    ground = '<g class="zone"><rect width="100" height="100" fill="#888888"/></g>'
    shadow = '<g class="shadow"><ellipse cx="50" cy="90" rx="45" ry="4" fill="#888888"/></g>'
    result = measured(ground+shadow+BOX)
    assert result.ok and result.bbox == (20, 20, 60, 60)
    assert values(result)['subject_share'].value == .16
    assert values(result)['edge_margin'].value == .2
    assert values(result)['delta_e'].value is None and not result.contacts


def test_contrast_reports_touching_and_overlapping_fills_with_pack_thresholds():
    body = BOX+'<rect x="60" y="20" width="20" height="40" fill="#010101"/>'
    result = measured(body)
    assert not result.ok and len(result.contacts) == 1
    assert not values(result)['delta_e'].ok and values(result)['delta_e'].level == 'warning'
    pack = replace(FLAT, limits=replace(FLAT.limits, min_delta_e=.01))
    assert measured(body, pack=pack).ok
    same = values(measured(BOX+BOX))['delta_e']  # one fill touching itself is one region of one material
    assert same.value is None and same.ok and '1 of one fill ignored' in same.detail


def test_disjoint_circles_with_overlapping_bounding_boxes_are_not_contacts():
    result = measured('<circle cx="30" cy="30" r="10" fill="#000000"/>'
                      '<circle cx="49" cy="49" r="10" fill="#010101"/>')
    assert result.ok and not result.contacts


def test_transformed_groups_nonzero_viewbox_css_and_inherited_tokens():
    source = ('<svg viewBox="10 20 100 100"><style>.body {fill:var(--dark)}</style>'
              '<g transform="translate(30 40) scale(2)"><rect class="body" width="20" height="10"/></g></svg>')
    result = look.measure(source, PALETTE)
    assert result.ok and result.bbox == (30,40,70,60)
    assert values(result)['subject_share'].value == .08
    assert apply(transform('translate(30 40) scale(2)'), (10,10)) == (50,60)


@pytest.mark.parametrize('body,name', [
    ('<g class="ground">'+BOX+'</g>', 'blank_frames'),
    ('<g style="display:none">'+BOX+'</g>', 'blank_frames'),
    ('<g opacity="0">'+BOX+'</g>', 'blank_frames'),
    ('<g transform="translate(100 0)">'+BOX+'</g>', 'blank_frames'),
    ('<rect width="100" height="100" fill="#000000"/>', 'subject_share'),
    ('<rect x="0" y="20" width="40" height="40" fill="#000000"/>', 'edge_margin'),
    ('<path d="M20 20 L50 20 L50 50 Z M60 60 L70 60 L70 70 Z" fill="#000000"/>', 'geometry'),
    ('<use href="#body"/>', 'geometry'),
    ('<rect x="20" y="20" width="40" height="40" fill="#abcabc"/>', 'geometry'),
])
def test_failures_have_numbers_and_do_not_pass_unmeasurable_shapes(body, name):
    result = measured(body)
    assert not result.ok and not values(result)[name].ok


def test_bezier_paths_are_source_sampled_and_close_commands_are_checked():
    points = path('M20 20 L60 20 Q80 40 60 60 C50 70 30 70 20 60 z')
    assert bounds(points) == pytest.approx((20,20,70,67.5))
    assert measured('<path d="M20 20L60 20L60 60L20 60z" fill="#000000"/>').ok
    from flat_svg_pictures.core.errors import Refused
    with pytest.raises(Refused):
        path('Z')


def test_installed_loop_checks_both_endpoints_and_nonblank_static_subject():
    plan = timeline.plan(spec())
    result = measured(BOX+'<g class="trip-token">'+BOX.replace('#000000','#ffffff')+'</g>', plan.css, plan=plan)
    assert result.ok and result.motion['loop_difference'] == 0
    assert result.motion['samples'] > 2 and not result.motion['blank_times']
    altered = replace(plan, css=plan.css.replace('100% { transform: translate(20px, 20px); opacity: 0',
                                              '100% { transform: translate(30px, 20px); opacity: 0'))
    assert not values(measured(BOX, altered.css, plan=altered))['loop_difference'].ok


def test_ground_only_loop_pose_fails_even_if_the_base_drawing_has_a_token():
    plan = timeline.plan(spec())
    result = measured('<g class="trip-token">'+BOX+'</g>', plan.css, plan=plan)
    assert not result.ok and 0 in result.motion['blank_times'] and 8 in result.motion['blank_times']


def test_plan_must_match_installed_css_and_unplanned_animation_is_not_a_pass():
    plan = timeline.plan(spec())
    assert not values(measured(BOX, plan=plan))['motion_evidence'].ok
    result = measured(BOX, '.x { animation: spin 8s ease-in-out infinite }')
    assert not result.ok and 'not run' in result.motion['source']
    extra = plan.css+'\n.x { animation: other 8s ease-in-out infinite }'
    assert not values(measured(BOX, extra, plan=plan))['motion_evidence'].ok


def test_zero_area_and_zero_alpha_do_not_count_as_subjects():
    assert values(measured('<rect x="20" y="20" width="0" height="40" fill="#000000"/>'))['blank_frames'].value == 1
    plan = timeline.plan(spec())
    result = measured('<g fill-opacity="0">'+BOX+'</g>', plan.css, plan=plan)
    assert 0 in result.motion['blank_times'] and not result.ok


def test_plan_override_and_inline_motion_cannot_receive_a_pass():
    plan = timeline.plan(spec())
    override = plan.css+'\n@keyframes trip-travel {0%{opacity:0}100%{opacity:1}}'
    result = measured(BOX, override, plan=plan)
    assert not result.ok and 'overridden' in result.motion['source']
    inline = BOX.replace('fill=', 'style="animation: other 8s ease-in-out infinite" fill=')
    assert not values(measured(inline))['motion_evidence'].ok


def test_a_circle_drawn_as_two_arcs_is_sampled_on_the_circle():
    for d in ('M30 50 A20 20 0 1 1 70 50 A20 20 0 1 1 30 50 Z', 'M30 50 a20 20 0 1 0 40 0 a20 20 0 1 0 -40 0 z',
              'M30,50a20,20,0,1,1,40,0a20,20,0,1,1-40,0z', 'M30 50a20 20 0 1140 0a20 20 0 11-40 0z'):
        points = path(d)
        assert bounds(points) == pytest.approx((30, 30, 70, 70), abs=1e-6)
        assert all(abs(((x-50)**2+(y-50)**2)**.5 - 20) < 0.01 for x, y in points), d
    assert measured('<path d="M30 50 A20 20 0 1 1 70 50 A20 20 0 1 1 30 50 Z" fill="#000000"/>').ok


def test_a_rounded_corner_arc_and_the_arc_edge_cases():
    points = path('M20 20 H52 A8 8 0 0 1 60 28 V60 H20 Z')
    assert bounds(points) == pytest.approx((20, 20, 60, 60))
    corner = [(x, y) for x, y in points if 52 < x < 60 and 20 < y < 28]
    assert corner and all(abs(((x-52)**2+(y-28)**2)**.5 - 8) < 0.01 for x, y in corner)
    # Radii too small are scaled up (a half circle), a rotated ellipse stays inside its box, zero radii draw a line.
    assert bounds(path('M0 0 A1 1 0 0 1 10 0 L5 -2 Z')) == pytest.approx((0, -5, 10, 0), abs=1e-6)
    assert bounds(path('M0 0 A10 5 90 0 1 0 20 L-1 10 Z')) == pytest.approx((-1, 0, 5, 20), abs=1e-6)
    line = path('M0 0 A0 5 0 0 1 10 0 L5 5 Z')
    assert all(y == 0 for x, y in line[:line.index((10, 0))+1])
    from flat_svg_pictures.core.errors import Refused
    with pytest.raises(Refused):
        path('M0 0 A5 5 0 2 1 10 0 Z')


def obj(style, body=BOX):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100" role="img" '
            'data-object="o" data-state="working"><title>t</title><style>{}</style>{}</svg>'.format(style, body))


SPIN = ('.spin { transform-box: fill-box; transform-origin: center; animation: spin 6s linear infinite } '
        '@keyframes spin { from { transform: rotate(0deg) } to { transform: rotate(360deg) } }')
WAVE = ('.arm { transform-box: view-box; transform-origin: 40px 40px; animation: wave 1.6s ease-in-out infinite } '
        '@keyframes wave { 0%, 100% { transform: rotate(0deg) } 50% { transform: rotate(-30deg) } }')


@pytest.mark.parametrize('style', [SPIN, WAVE])
def test_an_object_state_with_its_own_loop_is_measured_without_a_timeline(style):
    body = BOX + '<g class="spin arm"><rect x="30" y="30" width="20" height="10" rx="4" fill="#ffffff"/></g>'
    result = look.measure(obj(style, body), PALETTE)
    measures = values(result)
    assert result.ok, result.motion
    assert result.motion['source'].startswith('object loop')
    assert measures['loop_difference'].value == 0 and result.motion['samples'] >= 3
    assert result.motion['max_hz'] == pytest.approx(1 / (6 if style == SPIN else .8))


def test_an_object_loop_with_a_seam_too_fast_or_blank_fails_with_numbers():
    seam = obj('.a { animation: a 2s ease-in-out infinite } @keyframes a { 0% { opacity: 1 } 100% { opacity: .5 } }')
    assert values(look.measure(seam, PALETTE))['loop_difference'].value == 1
    fast = look.measure(obj('.a { animation: a .4s ease-in-out infinite } '
                            '@keyframes a { 0%, 100% { opacity: 1 } 50% { opacity: .5 } }',
                            '<g class="a">' + BOX + '</g>'), PALETTE)
    assert not values(fast)['motion_evidence'].ok and fast.motion['max_hz'] == pytest.approx(5)
    blank = look.measure(obj('.a { animation: a 2s ease-in-out infinite } '
                             '@keyframes a { 0%, 100% { opacity: 1 } 50% { opacity: 0 } }',
                             '<g class="a">' + BOX + '</g>'), PALETTE)
    assert blank.motion['blank_times'] == [1.0] and not blank.ok


def test_a_view_or_an_undefined_keyframe_without_a_plan_is_still_not_run():
    result = measured(BOX, WAVE)
    assert 'not run' in result.motion['source'] and not result.ok
    missing = look.measure(obj('.a { animation: nowhere 2s ease-in-out infinite }'), PALETTE)
    assert 'not run' in missing.motion['source'] and not missing.ok


def test_an_object_loop_that_flips_with_scale_x_is_measured_and_unknown_motion_is_not_run():
    flip = ('.f { transform-box: fill-box; transform-origin: center; animation: f 2s ease-in-out infinite } '
            '@keyframes f { 0%, 100% { transform: scaleX(1) } 50% { transform: scaleX(-1) scaleY(1) } }')
    result = look.measure(obj(flip, '<g class="f">' + BOX + '</g>'), PALETTE)
    assert result.motion['source'].startswith('object loop') and values(result)['loop_difference'].value == 0
    odd = flip.replace('scaleY(1)', 'perspective(9px)')
    unknown = look.measure(obj(odd, '<g class="f">' + BOX + '</g>'), PALETTE)
    assert 'not run' in unknown.motion['source'] and not unknown.ok
