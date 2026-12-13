"""Named profiles keep their family contracts when used on drawings beyond the proof subjects."""
import json
from dataclasses import replace

import pytest

from conftest import ROOT, SKILL
from flat_svg_pictures.app import stylepacks
from flat_svg_pictures.core import colors, lint, svg

SLUGS = ('silkscreen', 'assembly-line', 'line-cutaway', 'transit-map')


def selected(slug):
    pack = stylepacks.load(slug)
    palette = colors.parse_tokens((SKILL / 'styles' / slug / 'tokens.css').read_text(), 'css')
    return pack, palette


def findings(slug, fragment):
    pack, palette = selected(slug)
    source = ('<svg xmlns="http://www.w3.org/2000/svg" width="500" height="300" '
              'viewBox="0 0 500 300" role="img"><title>Independent contract probe</title>'
              + fragment + '</svg>')
    return {f.rule for f in lint.check_files({'probe.svg': source}, palette, pack)}


@pytest.mark.parametrize('slug,family', [('silkscreen', 'print'), ('assembly-line', 'flat'),
                                       ('line-cutaway', 'ink'), ('transit-map', 'ink')])
def test_profiles_have_complete_nonoverlapping_colour_jobs_and_no_broad_waivers(slug, family):
    pack, palette = selected(slug)
    assert pack.family == family
    names = [name for role in pack.roles.values() for name in role]
    assert len(names) == len(set(names))
    assert set(names) == set(palette)
    assert len(set(palette.values())) == len(palette)
    assert {rule for rule, enabled in pack.rules.items() if not enabled} <= {'radius'}
    assert pack.limits.max_motion_hz <= 3
    assert pack.camera and 'hold' in pack.camera
    prose = (SKILL / 'styles' / slug / 'STYLE.md').read_text()
    assert [line.split('.')[0] for line in prose.splitlines() if line.startswith('## ')] == [
        '## ' + str(i) for i in range(1, 11)]


def test_silkscreen_retains_real_plate_registration_and_opaque_ink_contracts():
    _, p = selected('silkscreen')
    valid = ('<g class="plate" data-ink="ochre" fill="' + p['ochre'] + '" '
             'style="mix-blend-mode:multiply" transform="translate(1 0)">'
             '<rect x="50" y="50" width="150" height="100"/></g>')
    assert findings('silkscreen', valid) == set()
    assert 'registration' in findings('silkscreen', valid.replace('translate(1 0)', 'translate(0 0)'))
    assert 'plates-per-area' in findings('silkscreen', valid.replace('<rect ', '<rect opacity="0.5" '))
    # The proof exercises the actual four-pull minimum, not a single-plate colour study.
    root = svg.parse((ROOT / 'examples/styles/silkscreen.svg').read_text())
    inks = [e.attrs['data-ink'] for e in root.children if 'plate' in svg.classes(e)]
    assert inks == ['ochre', 'clay', 'lagoon', 'key']
    assert 4 <= len(inks) <= 6


def test_assembly_line_keeps_flat_body_and_shared_radius_checks():
    _, p = selected('assembly-line')
    body = '<rect x="50" y="50" width="120" height="100" rx="8" fill="' + p['machine'] + '"/>'
    assert findings('assembly-line', body) == set()
    assert 'radius' in findings('assembly-line', body.replace('rx="8"', 'rx="0"'))
    assert 'stroke' in findings('assembly-line', body.replace('/>', ' stroke="' + p['caption'] + '"/>'))


@pytest.mark.parametrize('slug,width', [('line-cutaway', 8), ('transit-map', 1)])
def test_ink_styles_refuse_each_others_line_language(slug, width):
    _, p = selected(slug)
    mark = '<path d="M50 50 H200" fill="none" stroke="' + p['ink'] + '" stroke-width="' + str(width) + '"/>'
    assert 'weights' in findings(slug, mark)


def test_cutaway_admits_one_explanation_colour_and_still_requires_open_outlines():
    _, p = selected('line-cutaway')
    mark = '<path id="part" pathLength="1" d="M50 50 H200 V150" fill="none" stroke="' + p['flow'] + '" stroke-width="2"/>'
    assert findings('line-cutaway', mark) == set()
    assert 'ink-order' in findings('line-cutaway', mark.replace('fill="none"', 'fill="' + p['paper'] + '"'))
    pack, palette = selected('line-cutaway')
    # Even an explicitly role-assigned second hue cannot bypass the accent budget.
    expanded = replace(pack, roles=dict(pack.roles, accent=('flow', 'extra')))
    palette = dict(palette, extra='#277d99')
    source = ('<svg width="500" height="300" viewBox="0 0 500 300" role="img">'
              '<title>Two competing explanations</title>' + mark
              + mark.replace('id="part"', 'id="other"').replace(p['flow'], palette['extra']) + '</svg>')
    assert 'accents' in {f.rule for f in lint.check_files({'two.svg': source}, palette, expanded)}


def test_transit_map_has_four_services_and_rejects_an_unassigned_fifth():
    _, p = selected('transit-map')
    routes = ''.join('<path d="M50 {0} H300" fill="none" stroke="{1}" stroke-width="8"/>'.format(
        50 + i * 40, p[name]) for i, name in enumerate(('local', 'branch', 'loop', 'express')))
    assert findings('transit-map', routes) == set()
    extra = '<path d="M50 240 H300" fill="none" stroke="#d8af20" stroke-width="8"/>'
    assert {'colour', 'roles'} <= findings('transit-map', routes + extra)


@pytest.mark.parametrize('slug', SLUGS)
def test_new_styles_use_only_existing_pack_schema_and_features(slug):
    raw = json.loads((SKILL / 'styles' / slug / 'pack.json').read_text())
    assert raw['family'] in ('flat', 'ink', 'print')
    assert not set(raw['allow']) & {'gradients', 'filters', 'masks', 'patterns', 'translucency'}


def test_reciprocal_palette_swaps_are_current_and_preserve_every_nonpaint_byte():
    import hashlib
    import re

    records = json.loads((ROOT / 'examples/styles/mixed-style-token-swap-review.json').read_text())
    assert {(r['source_style'], r['palette_from']) for r in records} == {
        ('silkscreen', 'paper-cut'), ('paper-cut', 'silkscreen'),
        ('assembly-line', 'flat'), ('flat', 'assembly-line'),
        ('line-cutaway', 'transit-map'), ('transit-map', 'line-cutaway')}
    for record in records:
        source = (ROOT / record['source']).read_text()
        original = (colors.parse_tokens((SKILL / 'assets/tokens.css').read_text(), 'css')
                    if record['source_style'] == 'flat' else selected(record['source_style'])[1])
        target = (colors.parse_tokens((SKILL / 'assets/tokens.css').read_text(), 'css')
                  if record['palette_from'] == 'flat' else selected(record['palette_from'])[1])
        values = {original[k]: target[v] for k, v in record['role_token_map'].items()}
        expected = re.sub(r'#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?', lambda m: values.get(m[0], m[0]), source)
        actual = (ROOT / record['output']).read_text()
        assert actual == expected
        geometry = re.sub(r' (?:fill|stroke)="[^"]*"', '', actual)
        assert hashlib.sha256(geometry.encode()).hexdigest() == record['geometry_sha256']
        tokens = {name: values.get(value, value) for name, value in original.items()}
        assert lint.check_files({record['output']: actual}, tokens, stylepacks.load(record['source_style'])) == []


SWAPS = ROOT / 'examples/styles/swaps'


@pytest.mark.parametrize('name', sorted(path.name for path in SWAPS.glob('*-with-flat.svg')))
def test_swaps_into_the_flat_palette_use_only_the_current_default_tokens(name):
    """A swap drawn with the default flat tokens follows them when the palette changes: no retired colour stays."""
    import re

    tokens = colors.parse_tokens((SKILL / 'assets/tokens.css').read_text(), 'css')
    palette = {value.lower() for value in tokens.values()}
    used = {value.lower() for value in re.findall(r'#[0-9a-fA-F]{6}(?![0-9a-fA-F])', (SWAPS / name).read_text())}
    assert sorted(used - palette) == []
