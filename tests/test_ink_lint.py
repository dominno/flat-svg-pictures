"""Ink-only lint rules and documented ground-fill occlusion contracts."""
from dataclasses import replace

import pytest

from flat_svg_pictures.core import colors, lint, stylepack, timeline
from helpers import view
from test_stroke import INK, SPEC, stroke
from conftest import SKILL

PALETTE = colors.parse_tokens((SKILL / 'assets/tokens.css').read_text(), 'css')
INK_COLOUR, GROUND = PALETTE['caption'], PALETTE['zone-floor']
OUTLINE = '<path id="rim" pathLength="1" d="M0 0 L40 0" fill="none" stroke="{}" stroke-width="2"/>'.format(INK_COLOUR)
FILL = '<path data-ink-fill-for="rim" d="M0 0 L40 0 L20 20 Z" fill="{}"/>'.format(GROUND)


def findings(body, css='', pack=INK):
    return lint.check_files({'ink.svg': view(body, style=css)}, PALETTE, pack)


def rules(body, css='', pack=INK):
    return {f.rule for f in findings(body, css, pack)}


def test_generated_paths_and_ordered_reveal_lint_cleanly():
    css = timeline.plan({'name': 'sketch', 'duration': 4, 'draw': [
        {'id': 'rim', 't0': 0, 'd': 1}, {'id': 'handle', 't0': 1, 'd': 1}]}).css
    fragment = '<g stroke="{}">{}</g>'.format(INK_COLOUR, stroke.render(SPEC, INK))
    assert findings(fragment, css) == []
    assert 'stroke' in rules(fragment, css, stylepack.FLAT)


@pytest.mark.parametrize('body,css', [
    (OUTLINE.replace('stroke-width="2"', 'stroke-width="2.5"'), ''),
    ('<g stroke="{}" stroke-width="4"><path fill="none"/></g>'.format(INK_COLOUR), ''),
    (OUTLINE.replace('stroke-width="2"', 'style="stroke-width:4px"'), ''),
    ('', '.a {stroke:' + INK_COLOUR + ';stroke-width:4}'),
    ('', '@media screen {.a {stroke-width:4px}}'),
    ('<path class="a" fill="none" stroke-width="4"/>', '.a {stroke:' + INK_COLOUR + '}'),
    ('<g class="sign">' + OUTLINE.replace('stroke-width="2"', 'stroke-width="4"') + '</g>', ''),
])
def test_weights_rule_covers_attributes_inline_css_groups_and_signs(body, css):
    assert 'weights' in rules(body, css)
    assert 'weights' not in rules(body, css, replace(INK, rules={'weights': False}))


def test_empty_width_list_does_not_allow_ink_strokes():
    assert {'stroke', 'weights'} <= rules(OUTLINE, pack=replace(INK, weights=()))


def test_ground_fill_before_outline_is_allowed_after_a_background_line():
    assert findings(OUTLINE.replace('id="rim"', 'id="behind"') + FILL + OUTLINE) == []
    assert 'ink-order' in rules(OUTLINE + FILL)


@pytest.mark.parametrize('body', [
    FILL.replace('rim', 'absent') + OUTLINE,
    FILL.replace(GROUND, INK_COLOUR) + OUTLINE,
    FILL.replace('/>', ' stroke="{}" stroke-width="2"/>'.format(INK_COLOUR)) + OUTLINE,
    FILL + OUTLINE.replace('fill="none"', 'fill="{}"'.format(GROUND)),
    FILL + OUTLINE.replace('path ', 'g '),
    FILL + OUTLINE + OUTLINE,
])
def test_ink_order_rejects_bad_occlusion_contracts(body):
    assert 'ink-order' in rules(body)
    assert 'ink-order' not in rules(body, pack=replace(INK, rules={'ink-order': False}))


def test_draw_ids_catches_missing_repeated_and_unnormalized_targets():
    css = timeline.plan({'name': 'sketch', 'duration': 3, 'draw': [{'id': 'rim', 't0': 0, 'd': 1}]}).css
    assert rules(OUTLINE, css) == set()
    for body in ('', OUTLINE + OUTLINE, OUTLINE.replace('pathLength="1"', ''),
                 OUTLINE.replace('path ', 'g ')):
        assert 'draw-ids' in rules(body, css)
        assert 'draw-ids' not in rules(body, css, replace(INK, rules={'draw-ids': False}))
    assert 'draw-ids' not in rules('', css, stylepack.FLAT)


@pytest.mark.parametrize('name', ['face', 'cafe', 'abc', 'ff0000'])
def test_draw_ids_that_look_like_hex_colours_are_not_treated_as_paints(name):
    css = timeline.plan({'name': 'sketch', 'duration': 3, 'draw': [{'id': name, 't0': 0, 'd': 1}]}).css
    assert findings(OUTLINE.replace('id="rim"', 'id="{}"'.format(name)), css) == []
    assert 'colour' in rules(OUTLINE.replace('id="rim"', 'id="{}"'.format(name)),
                             css + '.a {fill:#123456}')
