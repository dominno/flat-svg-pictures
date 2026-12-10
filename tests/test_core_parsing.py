"""The pure parsers in core/: SVG elements, colours and tokens, CSS animations."""
import pytest

from flat_svg_pictures.core import colors, css, svg
from flat_svg_pictures.core.errors import Refused

SAMPLE = '''<?xml version="1.0"?>
<!-- a comment with <tags> inside -->
<svg xmlns="http://www.w3.org/2000/svg" width="10" height="8" viewBox="0 0 10 8">
  <title>A &amp; B</title>
  <style><![CDATA[.a { fill: #fff }]]></style>
  <g class="body part"><rect x="1" y="2" width="3" height="4"/></g>
</svg>'''


def test_svg_parse_builds_a_tree_with_attributes_text_and_lines():
    root = svg.parse(SAMPLE)
    assert root.tag == 'svg' and root.attrs['width'] == '10'
    title, style, group = root.children
    assert title.text == 'A & B' and style.text == '.a { fill: #fff }'
    rect = group.children[0]
    assert rect.tag == 'rect' and rect.line == 6 and rect.parent is group
    assert svg.classes(group) == {'body', 'part'} and svg.inside_class(rect, 'body')
    assert [element.tag for element in svg.walk(root)] == ['svg', 'title', 'style', 'g', 'rect']


@pytest.mark.parametrize('text', ['<svg><g></svg>', '<svg>', 'plain text', '<svg></svg><svg></svg>',
                                  '<svg a="1" a="2"></svg>'])
def test_svg_parse_refuses_text_that_is_not_one_well_formed_element(text):
    with pytest.raises(Refused):
        svg.parse(text)


def test_svg_scale_of_reads_scale_from_transforms():
    root = svg.parse('<svg><g transform="translate(4 5) scale(0.5)"><g transform="scale(2 2)">'
                     '<rect/></g></g></svg>')
    rect = root.children[0].children[0].children[0]
    assert svg.own_scale(root.children[0]) == 0.5
    assert svg.total_scale(rect) == pytest.approx(1.0)
    marked = svg.parse('<svg><g data-class="a" transform="scale(3)"><g transform="scale(0.5)"><rect/></g></g></svg>')
    assert svg.scale_in_object(marked.children[0].children[0].children[0]) == 0.5


@pytest.mark.parametrize('value,expected', [
    ('#ABC', '#aabbcc'), ('#a1b2c3', '#a1b2c3'), ('#a1b2c3ff', '#a1b2c3'), ('#00000029', '#00000029'),
    ('rgb(255, 0, 16)', '#ff0010'), ('rgba(0,0,0,0.5)', '#00000080'), ('none', None), ('url(#g)', None),
    ('var(--x)', None), ('currentColor', None), ('transparent', None)])
def test_colours_normalise_to_lowercase_hex(value, expected):
    assert colors.normalize(value) == expected


def test_named_colours_are_colours_but_never_tokens():
    assert colors.is_literal('red') and colors.normalize('red') == 'red'
    assert not colors.is_literal('none')


def test_tokens_parse_from_css_custom_properties():
    text = ':root {\n  --crate: #C8A165; /* wood */\n  --crate-shade: #a7814a;\n  --gap: 4px;\n  --shadow: rgba(0,0,0,.16);\n}'
    assert colors.parse_tokens(text, 'css') == {'crate': '#c8a165', 'crate-shade': '#a7814a', 'shadow': '#00000029'}


def test_tokens_parse_from_flat_or_nested_json():
    text = '{"crate": "#c8a165", "state": {"ok": {"$value": "#2e9e5b"}, "size": {"$value": "4px"}}}'
    assert colors.parse_tokens(text, 'json') == {'crate': '#c8a165', 'state-ok': '#2e9e5b'}


def test_tokens_refuse_broken_json():
    with pytest.raises(Refused):
        colors.parse_tokens('{"crate": ', 'json')


KEYFRAMES = '''
/* a comment */
.spin { animation: turn 2s linear infinite; transform-box: fill-box }
.bob, .lamp { animation: rise 1.2s ease-in-out 0.5s infinite alternate, glow 900ms steps(2) infinite }
@keyframes turn { from { transform: rotate(0deg) } to { transform: rotate(360deg) } }
@keyframes rise { 0%, 100% { transform: translateY(0) } 50% { transform: translateY(-4px) } }
@media (prefers-reduced-motion: reduce) { * { animation: none !important } }
'''


def test_css_reads_keyframes_with_from_to_and_lists():
    frames = css.keyframes(KEYFRAMES)
    assert [stop.at for stop in frames['turn']] == [0.0, 100.0]
    assert [stop.at for stop in frames['rise']] == [0.0, 50.0, 100.0]
    assert frames['rise'][1].declarations == 'transform: translateY(-4px)'


def test_css_reads_animation_shorthands_per_selector():
    found = css.animations(KEYFRAMES)
    turn = next(item for item in found if item.name == 'turn')
    assert turn.duration == 2.0 and turn.timing == 'linear' and turn.classes == ('spin',)
    glow = next(item for item in found if item.name == 'glow')
    assert glow.duration == 0.9 and glow.timing.startswith('steps(') and set(glow.classes) == {'bob', 'lamp'}
    rise = next(item for item in found if item.name == 'rise')
    assert rise.timing == 'ease-in-out' and rise.alternate


def test_css_finds_the_reduced_motion_block():
    assert css.has_reduced_motion(KEYFRAMES)
    assert not css.has_reduced_motion('.a { animation: x 1s }')


def test_css_ignores_the_reduced_motion_rules_as_animations():
    assert all(item.name != 'none' for item in css.animations(KEYFRAMES))
