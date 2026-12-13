"""The style, motion and object rules of `lint`, each with a passing and a failing picture."""
import pytest

from flat_svg_pictures.core import lint, objects
from flat_svg_pictures.core.errors import Refused

TOKENS = {'crate': '#c8a165', 'crate-shade': '#a7814a', 'crate-light': '#e0c08f', 'shadow': '#00000029',
          'sign-prohibit': '#d64545', 'sign-unknown': '#8a8f98', 'sign-ink': '#ffffff'}
HEAD = '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="48" viewBox="0 0 64 48" role="img"{}><title>t</title>'
REDUCED = '@media (prefers-reduced-motion: reduce) { * { animation: none !important } }'


def picture(body, root_attributes='', style=None):
    css = '<style>{}</style>'.format(style) if style is not None else ''
    return HEAD.format(root_attributes) + css + body + '</svg>'


def rules(text, path='p.svg'):
    return sorted({finding.rule for finding in lint.check_files({path: text}, TOKENS) if finding.level == 'error'})


def scaffold(state='idle'):
    spec = objects.ObjectSpec('crate', 'A crate that holds goods.', 96, 96, 88, 48, 'crate', state)
    return objects.render(spec, TOKENS)


def test_a_fresh_scaffold_passes_every_rule():
    assert lint.check_files({'crate.svg': scaffold()}, TOKENS) == []


def test_a_clean_body_passes():
    body = '<g class="body"><rect x="4" y="20" width="40" height="20" rx="4" fill="#C8A165"/></g>'
    assert rules(picture(body)) == []


@pytest.mark.parametrize('text,rule', [
    ('<svg><title>t</title></svg>', 'root'),
    (HEAD.format('').replace(' role="img"', '') + '</svg>', 'root'),
    (HEAD.format('').replace('<title>t</title>', '') + '</svg>', 'root'),
    (HEAD.format('').replace('0 0 64 48', '0 0 32 24') + '</svg>', 'root'),
    ('<svg><g></svg>', 'xml'),
    (picture('<linearGradient id="g"/>'), 'flat'),
    (picture('<g filter="url(#f)"><rect width="4" height="4" rx="2" fill="#c8a165"/></g>'), 'flat'),
    (picture('<rect width="40" height="20" rx="4" fill="#c8a165" stroke="#a7814a"/>'), 'stroke'),
    (picture('<rect width="40" height="20" rx="4" style="fill:#c8a165;stroke:#a7814a"/>'), 'stroke'),
    (picture('<rect width="40" height="20" rx="4" fill="#123456"/>'), 'colour'),
    (picture('<rect width="40" height="20" rx="4" fill="red"/>'), 'colour'),
    (picture('<rect class="a" width="40" height="20" rx="4"/>', style='.a { fill: #654321 }'), 'colour'),
    (picture('<rect width="40" height="20" rx="4" fill="#c8a165" opacity="0.5"/>'), 'opacity'),
    (picture('<rect width="40" height="20" rx="0" fill="#c8a165"/>'), 'radius'),
    (picture('<rect width="40" height="8" rx="2" fill="#c8a165"/>'), 'radius'),
    (picture('<g transform="scale(2)"><rect width="40" height="20" rx="4" fill="#c8a165"/></g>'), 'radius'),
    (picture('<text x="1" y="9">label</text>'), 'text'),
])
def test_each_style_rule_refuses_its_mistake(text, rule):
    assert rule in rules(text)


def test_strokes_and_sign_colours_are_allowed_inside_a_sign():
    body = ('<g class="sign" data-sign="prohibit"><circle cx="8" cy="8" r="6" fill="#d64545"/>'
            '<path d="M4 4 L12 12" stroke="#ffffff" stroke-width="2"/></g>')
    assert rules(picture(body)) == []


def test_zones_may_be_square_and_the_shadow_translucent():
    body = ('<rect class="zone" width="64" height="48" fill="#e0c08f"/>'
            '<g class="shadow"><ellipse cx="20" cy="44" rx="12" ry="3" fill="#00000029" opacity="1"/></g>')
    assert rules(picture(body)) == []


def test_radius_follows_the_shorter_side_on_screen():
    pill = '<rect width="40" height="6" rx="3" fill="#c8a165"/>'
    scaled = '<g transform="scale(0.5)"><rect width="80" height="40" rx="8" fill="#c8a165"/></g>'
    assert rules(picture(pill + scaled)) == []


def test_a_placed_object_is_judged_at_its_catalogue_size():
    placed = ('<g data-class="robot" data-s="1.5" transform="scale(1.5)">'
              '<rect width="40" height="12" rx="6" fill="#c8a165"/></g>')
    assert rules(picture(placed)) == []
    assert 'radius' in rules(picture(placed.replace(' data-class="robot" data-s="1.5"', '')))


def test_text_is_allowed_only_in_the_captions_of_a_view():
    caption = '<g class="captions"><text x="1" y="9">label</text></g>'
    assert rules(picture(caption, ' data-view="v"')) == []
    assert 'text' in rules(picture(caption, ' data-object="crate" data-floor="40" data-origin="32"'),
                           path='crate.svg')


BOB = '.bob { animation: bob 1.2s ease-in-out infinite } @keyframes bob { 0%, 100% { transform: translateY(0) } 50% { transform: translateY(-3px) } }'


def moving(style, body='<g class="bob"><rect width="40" height="20" rx="4" fill="#c8a165"/></g>'):
    return picture(body, style=style)


def test_eased_motion_with_reduced_motion_passes():
    assert rules(moving(BOB + REDUCED)) == []


@pytest.mark.parametrize('style,rule', [
    (BOB, 'reduced-motion'),
    (BOB.replace('ease-in-out', 'steps(4)') + REDUCED, 'steps'),
    (BOB.replace('1.2s', '0.2s') + REDUCED, 'rate'),
    ('.bob { animation: bob 2s ease-in-out infinite } @keyframes bob { 0% { opacity: 1 } 5% { opacity: 0 } '
     '100% { opacity: 1 } }' + REDUCED, 'rate'),
    ('.bob { animation: gone 2s ease-in-out infinite }' + REDUCED, 'keyframes'),
    ('.bob { animation: k 20s ease infinite } @keyframes k { ' + ' '.join(
        '{}% {{ opacity: {} }}'.format(at * 5, at % 2) for at in range(21)) + ' }' + REDUCED, 'budget'),
])
def test_each_motion_rule_refuses_its_mistake(style, rule):
    assert rule in rules(moving(style))


def test_a_moved_element_may_not_carry_its_own_transform():
    body = '<g class="bob" transform="translate(4 4)"><rect width="40" height="20" rx="4" fill="#c8a165"/></g>'
    assert 'transform' in rules(moving(BOB + REDUCED, body))


def test_linear_timing_is_a_warning_unless_the_motion_is_whole_turns():
    turn = ('.bob { animation: t 2s linear infinite } @keyframes t { from { transform: rotate(0deg) } '
            'to { transform: rotate(360deg) } }' + REDUCED)
    slide = turn.replace('rotate(360deg)', 'rotate(90deg)')
    assert lint.check_files({'p.svg': moving(turn)}, TOKENS) == []
    assert [f.rule for f in lint.check_files({'p.svg': moving(slide)}, TOKENS)] == ['linear']


def test_an_object_still_state_never_moves():
    still = scaffold().replace('<g class="body">', '<g class="body bob">').replace(
        '</title>', '</title><style>{}</style>'.format(BOB + REDUCED))
    assert 'states' in rules(still, 'crate.svg')


def test_state_files_must_be_in_the_table_and_share_the_canvas():
    base = scaffold()
    blocked = scaffold(state='blocked')
    assert lint.check_files({'crate.svg': base, 'crate--blocked.svg': blocked}, TOKENS) == []
    wrong_state = scaffold(state='melting')
    bigger = blocked.replace('width="96" height="96" viewBox="0 0 96 96"', 'width="98" height="96" viewBox="0 0 98 96"')
    found = lint.check_files({'crate.svg': base, 'crate--melting.svg': wrong_state, 'crate--blocked.svg': bigger},
                             TOKENS)
    assert {(f.path, f.rule) for f in found} >= {('crate--melting.svg', 'states'), ('crate--blocked.svg', 'states')}


def test_a_moving_state_scaffold_moves_and_passes():
    working = scaffold(state='working')
    assert '@keyframes' in working
    assert lint.check_files({'crate.svg': scaffold(), 'crate--working.svg': working}, TOKENS) == []


def test_a_state_with_a_sign_must_show_it():
    blocked = scaffold(state='blocked').replace('data-sign="prohibit"', 'data-sign="info"')
    found = lint.check_files({'crate.svg': scaffold(), 'crate--blocked.svg': blocked}, TOKENS)
    assert [(f.path, f.rule) for f in found] == [('crate--blocked.svg', 'states')]


def test_object_names_are_checked():
    for bad in ('Crate', 'two--dashes', '1box', 'box_1', ''):
        with pytest.raises(Refused):
            objects.validate_name(bad)
    assert objects.validate_name('cargo-box2') == 'cargo-box2'


def test_the_material_needs_three_tones_and_a_shadow():
    assert objects.choose_material(TOKENS, None).name == 'crate'
    with pytest.raises(Refused):
        objects.choose_material(TOKENS, 'sign')
    with pytest.raises(Refused):
        objects.choose_material({'crate': '#c8a165'}, None)


@pytest.mark.parametrize('change', [{'floor': 120}, {'origin': -1}, {'width': 8}, {'what': ' '},
                                    {'material': 'steel'}])
def test_the_scaffold_refuses_a_bad_spec(change):
    fields = dict(name='crate', what='A crate.', width=96, height=96, floor=88, origin=48, material='crate')
    fields.update(change)
    with pytest.raises(Refused):
        objects.render(objects.ObjectSpec(**fields), TOKENS)


def test_the_scaffold_refuses_a_sign_without_its_colour():
    spec = objects.ObjectSpec('crate', 'A crate.', 96, 96, 88, 48, 'crate', 'blocked')
    with pytest.raises(Refused):
        objects.render(spec, {key: value for key, value in TOKENS.items() if key != 'sign-prohibit'})


@pytest.mark.parametrize('second', [
    '.b { animation-name: bob }',  # the duration is declared for another selector, not for this one
    '.b { animation-name: bob } .b { animation-duration: 1.2s }',  # longhands split across rules
    '.b { animation: bob ease-in-out infinite }',  # a shorthand without a duration
])
def test_a_missing_duration_is_not_read_as_a_zero_second_stroke(second):
    body = ('<g class="bob"><rect width="40" height="20" rx="4" fill="#c8a165"/></g>'
            '<g class="b"><rect y="24" width="40" height="20" rx="4" fill="#c8a165"/></g>')
    assert 'rate' not in rules(moving(BOB + ' ' + second + REDUCED, body))


def test_a_declared_fast_duration_is_still_a_rate_finding():
    body = '<g class="b"><rect width="40" height="20" rx="4" fill="#c8a165"/></g>'
    fast = BOB + ' .b { animation-name: bob; animation-duration: 0.2s }' + REDUCED
    assert 'rate' in rules(moving(fast, body))
