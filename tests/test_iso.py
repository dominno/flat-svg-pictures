"""Projection, primitives, cuts, deterministic fragments and the isolated iso lint family."""
import json
import math
from dataclasses import replace

import pytest

from conftest import SKILL
from flat_svg_pictures.app import stylepacks
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core import colors, iso, lint, stylepack, svg
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.iso_geometry import project
from flat_svg_pictures.port import files
from helpers import view
from test_files_port import FakeFiles

TOKENS = colors.parse_tokens((SKILL / 'assets/tokens.css').read_text(), 'css')
PACK = stylepack.parse((SKILL / 'styles/_test-iso/pack.json').read_text())
BOX = {'type': 'box', 'size': [40, 30, 20], 'material': 'wood'}
PRISM = {'type': 'prism', 'height': 20, 'material': 'steel',
         'footprint': [[0, 0], [40, 0], [40, 15], [20, 15], [20, 30], [0, 30]]}
CYL = {'type': 'cyl', 'radius': 15, 'height': 25, 'material': 'teal'}
STACK = {'type': 'stack', 'size': [35, 25], 'material': 'paper',
         'layers': [{'height': 5}, {'height': 7, 'material': 'wood'}, {'height': 4, 'material': 'steel'}]}


def scene(*objects):
    return iso.render({'objects': list(objects), 'seed': 17}, TOKENS)


def faces(fragment):
    return [e for e in svg.walk(svg.parse(fragment)) if e.tag == 'polygon']


def findings(body, style='', pack=PACK):
    return lint.check_files({'iso.svg': view(body, style=style)}, TOKENS, pack)


def rules(body, style='', pack=PACK):
    return {f.rule for f in findings(body, style, pack)}


def face(**attrs):
    data = {'points': '0,0 17.320508,10 17.320508,30 0,20', 'data-face': 'right',
            'data-material': 'wood', 'data-depth': '20', 'fill': TOKENS['wood-shade']}
    data.update(attrs)
    return '<polygon ' + ' '.join('{}="{}"'.format(k, v) for k, v in data.items()) + '/>'


def test_projection_has_the_three_axes_and_an_upward_z():
    assert project((0, 0, 0)) == (0, 0)
    assert project((0, 0, 20)) == (0, -20)
    for vertex, angle in [((20, 0, 0), 30), ((0, 20, 0), 150)]:
        x, y = project(vertex)
        assert math.degrees(math.atan2(y, x)) == pytest.approx(angle)


@pytest.mark.parametrize('primitive', [BOX, PRISM, CYL, STACK])
@pytest.mark.parametrize('cut', [None, {'face': 'top'}, {'face': 'left'}, {'face': 'right', 'steps': 4}])
def test_generated_primitives_and_cuts_pass_all_iso_checks(primitive, cut):
    obj = dict(primitive, at=[40, -20, 5], bias=3)
    if cut is not None:
        obj['cut'] = cut
    fragment = scene(obj)
    assert findings(fragment) == []
    assert fragment == scene(obj)
    assert all(e.tag in ('g', 'polygon') for e in svg.walk(svg.parse(fragment)))
    if cut:
        assert any(e.attrs.get('data-hatch') == 'true' for e in faces(fragment))
        assert len(faces(fragment)) > len(faces(scene(primitive)))


def test_box_is_three_faces_in_the_material_triple_and_world_depth():
    result = faces(scene(BOX))
    assert len(result) == 3
    assert {e.attrs['data-face']: e.attrs['fill'] for e in result} == {
        'top': TOKENS['wood-light'], 'left': TOKENS['wood'], 'right': TOKENS['wood-shade']}
    assert all(float(e.attrs['data-depth']) > 0 for e in result)
    assert [float(e.attrs['data-depth']) for e in result] == sorted(float(e.attrs['data-depth']) for e in result)


def test_cylinder_has_polygon_ellipse_and_vertical_facets():
    result = faces(scene(CYL))
    top = next(e for e in result if e.attrs['data-face'] == 'top')
    assert len(top.attrs['points'].split()) == 24
    assert len(result) == 13
    assert all(e.attrs['data-iso-curve'] == 'cyl' for e in result)
    assert all(len(e.attrs['points'].split()) == 4 for e in result if e is not top)


def test_stack_uses_each_layer_height_and_material():
    result = faces(scene(STACK))
    assert len(result) == 9
    assert {e.attrs['data-material'] for e in result} == {'paper', 'wood', 'steel'}
    coords = [float(p.split(',')[1]) for e in result for p in e.attrs['points'].split()]
    assert min(coords) == -16


def test_scene_sorts_faces_globally_and_bias_shifts_a_composite_component():
    fragment = scene(dict(BOX, at=[50, 50, 0]), BOX, dict(CYL, bias=80))
    depths = [float(e.attrs['data-depth']) + float(e.attrs.get('data-bias', 0)) for e in faces(fragment)]
    assert depths == sorted(depths)
    assert findings(fragment) == []


def test_cut_removes_original_cap_and_builds_stairs_with_filled_hatching():
    fragment = scene(dict(BOX, cut={'face': 'right', 'depth': 20, 'steps': 3}))
    result = faces(fragment)
    assert 'pattern' not in fragment and 'stroke=' not in fragment
    cuts = [e for e in result if e.attrs.get('data-cut') == 'true']
    assert {e.attrs['data-face'] for e in cuts} >= {'top', 'right'}
    assert any(e.attrs.get('data-hatch') == 'true' and e.attrs['data-face'] == 'right' for e in cuts)
    assert not any(e.attrs['points'] == next(f for f in faces(scene(BOX))
                   if f.attrs['data-face'] == 'top').attrs['points'] for e in result)


@pytest.mark.parametrize('changes', [
    {'type': 'sphere'}, {'size': [0, 2, 3]}, {'size': [True, 2, 3]}, {'size': [float('nan'), 2, 3]},
    {'size': [float('inf'), 2, 3]}, {'size': [10**400, 2, 3]}, {'at': [1, 2]}, {'bias': '2'},
    {'material': 'missing'}, {'unknown': 1}, {'height': 5}, {'cut': {'face': 'bottom'}},
    {'cut': {'depth': 50}}, {'cut': {'steps': 1}}, {'cut': {'steps': True}}, {'cut': {'steps': 17}},
])
def test_bad_primitives_are_refused(changes):
    with pytest.raises(Refused):
        scene(dict(BOX, **changes))


@pytest.mark.parametrize('obj', [dict(CYL, facets=7), dict(CYL, facets=10), dict(CYL, radius=-1),
                                dict(STACK, layers=[]), dict(STACK, layers=[{'height': 0}]),
                                dict(PRISM, footprint=[[0, 0], [5, 0], [7, 5], [0, 5]]),
                                dict(PRISM, footprint=[[0, 0], [5, 0], [5, 0], [0, 5]])])
def test_bad_nonbox_shapes_are_refused(obj):
    with pytest.raises(Refused):
        scene(obj)


@pytest.mark.parametrize('text', ['{', '[]', '{"objects":[],"objects":[]}',
                                '{"objects":[],"extra":1}', '{"objects":[]}'])
def test_bad_json_and_empty_scenes_are_refused(text):
    with pytest.raises(Refused):
        iso.render(iso.parse(text), TOKENS)


def test_opaque_triples_required_and_seed_has_no_runtime_dependency():
    for bad in ('#1234', 'rgba(0,0,0,0.5)', 'var(--other)'):
        with pytest.raises(Refused):
            iso.render({'objects': [BOX]}, dict(TOKENS, wood=bad))
    assert iso.render({'objects': [BOX]}, TOKENS) == scene(BOX)
    with pytest.raises(Refused, match='seed'):
        iso.render({'objects': [BOX], 'seed': True}, TOKENS)


def test_prism_clockwise_input_is_normalized():
    assert scene(PRISM) == scene(dict(PRISM, footprint=list(reversed(PRISM['footprint']))))


@pytest.mark.parametrize('attributes', [{'points': '0,0 10,0 10,10'}, {'points': '0,0 nan,1 2,3'},
                                      {'points': '0,0 1,1 0,0'}, {'transform': 'rotate(2)'},
                                      {'transform': 'scale(2 1)'}, {'transform': 'matrix(1 0 1 1 0 0)'}])
def test_axis_drift_and_invalid_polygons_are_found(attributes):
    assert 'iso-axes' in rules(face(**attributes))


def test_axis_tolerance_and_nested_transforms_are_checked_on_screen():
    assert 'iso-axes' not in rules('<g transform="translate(10 20) scale(2)">' + face() + '</g>')
    assert 'iso-axes' not in rules(face(transform='rotate(0.49)'))
    assert 'iso-axes' in rules(face(transform='rotate(0.51)'))
    assert 'iso-axes' in rules('<g transform="rotate(5)">' + face() + '</g>')
    assert 'iso-axes' in rules(face(style='transform:rotate(5deg)'))
    assert 'iso-axes' in rules(face(), 'polygon {transform: rotate(5deg)}')


@pytest.mark.parametrize('attrs', [{'fill': TOKENS['wood']}, {'data-face': 'bottom'},
                                 {'data-material': 'missing'}, {'fill': 'var(--wood-shade)'}])
def test_tones_check_the_face_and_complete_material_triple(attrs):
    assert 'iso-tones' in rules(face(**attrs))


def test_tones_honor_inline_and_stylesheet_cascade_and_group_inheritance():
    assert 'iso-tones' in rules(face(style='fill:' + TOKENS['wood']))
    assert 'iso-tones' in rules(face(), 'polygon {fill:' + TOKENS['wood'] + '}')
    assert findings('<g fill="{}">{}</g>'.format(TOKENS['wood-shade'], face().replace(
        ' fill="{}"'.format(TOKENS['wood-shade']), ''))) == []
    assert findings(face(**{'class': 'a', 'id': 'b'}),
                    '#b {fill:' + TOKENS['wood-shade'] + '} .a {fill:' + TOKENS['wood'] + '}') == []


def test_order_requires_depth_and_valid_bias_and_checks_across_groups():
    assert 'iso-order' in rules(face() + '<g>' + face(**{'data-depth': '10'}) + '</g>')
    assert 'iso-order' not in rules(face() + face(**{'data-depth': '10', 'data-bias': '20'}))
    assert 'iso-order' not in rules(face() + '<g data-bias="20">' + face(**{'data-depth': '10'}) + '</g>')
    for attrs in ({'data-depth': 'nan'}, {'data-depth': ''}, {'data-bias': 'inf'}, {'data-bias': 'front'}):
        assert 'iso-order' in rules(face(**attrs))


@pytest.mark.parametrize('body,css', [
    (face(opacity='0.5'), ''), (face(style='fill-opacity:.5'), ''),
    ('<g opacity=".5">' + face() + '</g>', ''), (face(fill='#1234'), ''),
    (face(fill='rgba(0,0,0,0.5)'), ''), (face(fill='transparent'), ''),
    (face(), 'polygon {opacity:.5}'), (face(), '@keyframes fade {to {fill-opacity:.5}}'),
])
def test_no_translucent_solids_in_attributes_inheritance_or_css(body, css):
    assert 'iso-alpha' in rules(body, css)


def test_opaque_declarations_are_allowed_even_when_base_opacity_rule_is_disabled():
    selected = replace(PACK, rules=stylepack.FrozenMap((('opacity', False),)))
    assert 'iso-alpha' not in rules(face(opacity='1', style='fill-opacity:100%'), pack=selected)
    assert 'iso-alpha' in rules(face(opacity='.8'), pack=selected)


def test_ink_is_only_in_label_groups_at_pack_weights():
    line = '<path d="M0 0L10 10" fill="none" stroke="{}" stroke-width="2"/>'.format(TOKENS['slate'])
    assert findings('<g class="label">' + line + '</g>') == []
    assert 'stroke' in rules(line)
    assert 'stroke' in rules('<g class="sign">' + line + '</g>')
    assert 'stroke' in rules('<g class="label">' + line.replace('width="2"', 'width="3"') + '</g>')
    assert 'stroke' in rules('<g stroke="{}">{}</g>'.format(TOKENS['slate'], face()))
    assert 'stroke' in rules(face(), 'polygon {stroke:' + TOKENS['slate'] + ';stroke-width:2}')


def test_iso_rules_only_run_for_family_iso_and_obey_rule_switches():
    bad = face(opacity='.5', points='0,0 10,0 10,10', fill=TOKENS['wood'])
    assert not {f.rule for f in findings(bad, pack=stylepack.FLAT)} & {'iso-axes', 'iso-tones', 'iso-alpha'}
    selected = replace(PACK, rules=stylepack.FrozenMap(tuple((r, False) for r in
                       ('iso-axes', 'iso-tones', 'iso-order', 'iso-alpha'))))
    assert not {f.rule for f in findings(bad, pack=selected)} & {'iso-axes', 'iso-tones', 'iso-alpha'}


def test_private_fixture_does_not_change_style_discovery_or_doctor():
    assert [p.slug for p in stylepacks.list_styles()] == ['flat', 'iso-diorama', 'paper-cut', 'pictogram']
    assert not any('_test-' in c.name for c in stylepacks.validate_all())
    assert PACK.family == 'iso'


def test_cli_writes_fragment_with_default_tokens_and_repeatable_bytes(tmp_path, capsys):
    source, out = tmp_path / 'scene.json', tmp_path / 'nested/fragment.svg'
    source.write_text(json.dumps({'objects': [BOX, CYL, STACK]}))
    for _ in range(2):
        assert main(['iso', str(source), '--out', str(out), '--json']) == 0
        assert json.loads(capsys.readouterr().out) == {'ok': True, 'written': str(out)}
        assert out.read_text() == scene(BOX, CYL, STACK)


def test_cli_missing_and_malformed_scenes_do_not_overwrite_output(tmp_path, capsys):
    source, out = tmp_path / 'scene.json', tmp_path / 'fragment.svg'
    out.write_text('keep')
    assert main(['iso', str(source), '--out', str(out), '--json']) == 1
    assert not json.loads(capsys.readouterr().out)['ok']
    source.write_text('{')
    assert main(['iso', str(source), '--out', str(out), '--json']) == 4
    assert not json.loads(capsys.readouterr().out)['ok']
    assert out.read_text() == 'keep'


def test_use_case_reads_scene_and_writes_fragment_through_files_port():
    from flat_svg_pictures.app import iso as app_iso
    fake = FakeFiles({'/scene.json': json.dumps({'objects': [BOX]})})
    with files.use.bound(fake):
        assert app_iso.run('/scene.json', '/out.svg', str(SKILL / 'assets/tokens.css')) == '/out.svg'
    assert fake.contents['/out.svg'] == scene(BOX)


def test_cylinder_exemption_keeps_side_edges_vertical():
    assert 'iso-axes' in rules(face(**{'data-iso-curve': 'cyl', 'transform': 'rotate(5)'}))
    assert 'iso-axes' in rules(face(**{'data-iso-curve': 'cyl', 'points': '0,0 5,0 8,8'}))


def test_label_requires_a_group_and_solid_alpha_cannot_hide_in_shadow():
    assert 'iso-tones' in rules(face(**{'class': 'label', 'fill': TOKENS['wood']}))
    assert 'iso-alpha' in rules('<g class="shadow">' + face(opacity='.5') + '</g>')
    assert 'stroke' in rules('', '.body:hover {stroke:' + TOKENS['slate'] + '}')
    assert 'iso-tones' in rules(face(), 'polygon:hover {fill:' + TOKENS['wood'] + '}')


def test_invalid_cut_face_type_is_refused_and_cli_requires_output():
    with pytest.raises(Refused, match='cut.face'):
        scene(dict(BOX, cut={'face': []}))
    with pytest.raises(SystemExit) as stopped:
        main(['iso', 'scene.json'])
    assert stopped.value.code == 2


def test_cli_fragment_lints_with_a_project_iso_pack_and_custom_tokens(tmp_path, capsys):
    palette = dict(TOKENS, wood='#123456', **{'wood-light': '#234567', 'wood-shade': '#012345'})
    token_path = tmp_path / 'tokens.json'
    token_path.write_text(json.dumps(palette))
    source, fragment, canvas = (tmp_path / name for name in ('scene.json', 'fragment.svg', 'view.svg'))
    source.write_text(json.dumps({'objects': [BOX]}))
    assert main(['iso', str(source), '--out', str(fragment), '--tokens', str(token_path)]) == 0
    assert 'iso: wrote' in capsys.readouterr().out
    canvas.write_text(view(fragment.read_text()))
    fixture = json.loads((SKILL / 'styles/_test-iso/pack.json').read_text())
    fake = FakeFiles({stylepacks.STYLES + '/test-iso/pack.json': json.dumps(fixture),
                      str(canvas): canvas.read_text()})
    with files.use.bound(fake):
        assert main(['lint', str(canvas), '--tokens', str(token_path), '--style', 'test-iso', '--json']) == 0
    assert json.loads(capsys.readouterr().out)['findings'] == []
