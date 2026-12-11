"""Public ink proofs exercise the packs, generated draw grammar and optional dash-role rule."""
import json
from dataclasses import replace

import pytest

from conftest import ROOT, SKILL
from flat_svg_pictures.core import colors, lint, look, stylepack, svg, timeline
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.look_scene import matches
from helpers import view

SLUGS = ('drafting', 'sketchnote', 'whiteboard', 'night-board')


def loaded(slug):
    folder = SKILL / 'styles' / slug
    return (stylepack.parse((folder / 'pack.json').read_text()),
            colors.parse_tokens((folder / 'tokens.css').read_text(), 'css'))


@pytest.mark.parametrize('slug', SLUGS)
def test_public_ink_proofs_and_second_subjects(slug):
    pack, tokens = loaded(slug)
    assert pack.family == 'ink' and set(tokens) == {name for role in pack.roles.values() for name in role}
    for subdir in ('', 'sketches'):
        source = (ROOT / 'examples/styles' / subdir / (slug + '.svg')).read_text()
        assert lint.check_files({'proof.svg': source}, tokens, pack) == []
        plan = None if subdir else timeline.plan(json.loads(
            (ROOT / 'examples/styles' / (slug + '.timeline.json')).read_text()))
        result = look.measure(source, tokens, pack, plan)
        assert result.ok, result


def test_exact_signal_roles_and_distinct_tool_languages():
    night, _ = loaded('night-board')
    assert night.roles['accent'] == ('attention', 'value', 'correct', 'wrong')
    assert night.max_accents == 4 and night.dash_role == 'wrong'
    drafting, _ = loaded('drafting')
    assert len(drafting.weights) == 4 and drafting.max_accents == 0
    sketch, _ = loaded('sketchnote')
    assert sketch.max_accents == 1
    board, _ = loaded('whiteboard')
    assert len(board.roles['ink']) == 3
    assert set(board.camera) == {'hold', 'pan', 'full-view'}


def dash_findings(body, css='', enabled=True):
    pack, tokens = loaded('night-board')
    pack = replace(pack, rules={'ink-dashes': enabled})
    return [f for f in lint.check_files({'p.svg': view(body, style=css)}, tokens, pack) if f.rule == 'ink-dashes']


DASH = '<path class="route" d="M20 20L80 80" fill="none" stroke="{paint}" stroke-width="3" stroke-dasharray="9 9"/>'


@pytest.mark.parametrize('paint,ok', [('#ff868b', True), ('#8de0b6', False), ('#ecede3', False),
                                     ('var(--wrong)', True), ('var(--correct)', False),
                                     ('currentColor', False), ('var(--missing)', False)])
def test_dash_role_checks_literal_and_token_paints(paint, ok):
    assert bool(dash_findings(DASH.format(paint=paint))) is not ok
    assert not dash_findings(DASH.format(paint=paint), enabled=False)


@pytest.mark.parametrize('body,css', [
    ('<g stroke="#8de0b6" stroke-width="3" stroke-dasharray="9 9"><path d="M20 20L80 80" fill="none"/></g>', ''),
    ('<path class="route" d="M20 20L80 80" fill="none" style="stroke:#8de0b6;stroke-width:3;stroke-dasharray:9 9"/>', ''),
    ('<g class="routes"><path class="route" d="M20 20L80 80" fill="none"/></g>',
     '.routes {stroke:#8de0b6;stroke-width:3} .routes path.route {stroke-dasharray:9 9}'),
    ('<path class="route" d="M20 20L80 80" fill="none" stroke-dasharray="9 9"/>',
     'path.route:hover {stroke:#8de0b6;stroke-width:3;stroke-dasharray:9 9}'),
])
def test_dash_role_covers_inheritance_inline_css_and_stylesheets(body, css):
    assert dash_findings(body, css)


def test_dash_role_allows_solid_overrides_and_normalized_draw_masks():
    assert not dash_findings('<g stroke="#8de0b6" stroke-dasharray="9 9">'
                             '<path d="M20 20L80 80" fill="none" stroke-dasharray="none"/></g>')
    source = DASH.format(paint='#8de0b6').replace('stroke-dasharray="9 9"',
                                                'stroke-dasharray="1" pathLength="1"')
    assert not dash_findings(source)
    # The same dash length on an ordinary path is physically repeated and is not a draw-mask exemption.
    assert dash_findings(source.replace(' pathLength="1"', ''))
    pack, tokens = loaded('night-board')
    assert not [f for f in lint.check_files({'p.svg': view(DASH.format(paint='#8de0b6'))}, tokens,
                                          replace(pack, dash_role=None)) if f.rule == 'ink-dashes']


@pytest.mark.parametrize('change', [dict(dash_role='absent'), dict(dash_role=''), dict(dash_role=False),
                                    dict(dash_role=3), dict(dash_role=[]), dict(family='flat', dash_role='wrong')])
def test_invalid_dash_role_schema_is_refused(change):
    data = json.loads((SKILL / 'styles/night-board/pack.json').read_text())
    with pytest.raises(Refused, match='dash_role'):
        stylepack.parse(json.dumps(dict(data, **change)))


def test_draw_owner_and_selector_list_are_measurable():
    root = svg.parse(view('<path id="rim-echo" data-ink-owner="rim"/>'))
    path = next(e for e in svg.walk(root) if e.tag == 'path')
    assert matches(path, '#rim, [data-ink-owner="rim"]')
    assert not matches(path, '[data-ink-owner="other"]')
    with pytest.raises(Refused, match='selector'):
        matches(path, '[arbitrary="value"]')


def test_original_sources_rebuild_byte_identically_and_swaps_only_change_paint(tmp_path):
    import runpy
    import re
    source_dir = ROOT / 'examples/styles'
    builder = runpy.run_path(str(source_dir / 'build_ink_examples.py'))
    # All functions share runpy's globals; redirect only generated output, never installed source assets.
    builder['drafting'].__globals__['OUT'] = tmp_path
    for name in ('drafting', 'sketchnote', 'whiteboard', 'night', 'sketches', 'token_swaps'):
        builder[name]()
    for generated in sorted(tmp_path.rglob('*')):
        if generated.is_file():
            assert generated.read_bytes() == (source_dir / generated.relative_to(tmp_path)).read_bytes()
    strip_colour = lambda text: re.sub(r'#[0-9a-f]{6}\b', '#PAINT', text)
    for swapped in (source_dir / 'swaps').glob('*-in-*.svg'):  # this builder's swaps; other styles name theirs X-with-Y
        original = source_dir / (swapped.name.split('-in-')[0] + '.svg')
        assert original.read_text() != swapped.read_text()
        assert strip_colour(original.read_text()) == strip_colour(swapped.read_text())
