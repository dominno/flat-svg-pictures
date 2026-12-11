"""Ink geometry and the stroke command: seeded, normalized paths in pack width classes."""
import copy
import hashlib
import json
import math
import re

import pytest

from helpers import public_styles

from conftest import SKILL
from flat_svg_pictures.app import stroke as usecase, stylepacks
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core import stroke, stylepack, svg
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.port import files
from test_files_port import FakeFiles

INK_TEXT = (SKILL / 'styles/_test-ink/pack.json').read_text()
INK = stylepack.parse(INK_TEXT)
SPEC = {'style': 'test-ink', 'seed': 1729, 'weight': 2, 'strokes': [
    {'id': 'rim', 'points': [[20, 20], [90, 20], [90, 70], [20, 70]], 'closed': True, 'second_pass': True},
    {'id': 'handle', 'start': [90, 30], 'segments': [
        {'type': 'Q', 'control': [120, 10], 'to': [120, 45]},
        {'type': 'C', 'control1': [125, 70], 'control2': [105, 75], 'to': [90, 60]},
        {'type': 'L', 'to': [90, 55]}]}]}


def paths(spec=SPEC):
    return svg.parse('<g>' + stroke.render(spec, INK) + '</g>').children


def coords(path):
    values = [float(value) for value in re.findall(r'-?\d+(?:\.\d+)?', path.attrs['d'])]
    return list(zip(values[::2], values[1::2]))


def test_seed_gives_identical_bytes_and_other_seeds_change_the_geometry():
    first = stroke.render(SPEC, INK)
    assert first == stroke.render(copy.deepcopy(SPEC), INK)
    assert first != stroke.render(dict(SPEC, seed=1730), INK)
    assert hashlib.sha256(first.encode()).hexdigest() == 'c78a222f0c873c01ca85b0c8dd2923aa510d133f489d0a80a1e51441a0619b6d'
    assert all(path.attrs['pathLength'] == '1' for path in paths())
    assert {path.attrs['stroke-width'] for path in paths()} == {'1', '2', '3'}
    assert all(path.attrs['fill'] == 'none' for path in paths())


def test_closed_stroke_continues_past_closure_and_pressure_is_a_short_wider_start():
    main_path, start, echo = paths()[:3]
    points = coords(main_path)
    # Perimeter is 240 px; the extra opening-edge pass continues beyond it.
    assert sum(math.dist(a, b) for a, b in zip(points, points[1:])) > 240
    assert points[-1][0] > points[0][0] + 2 and abs(points[-1][1] - points[0][1]) < 3
    assert 'Z' not in main_path.attrs['d']
    assert coords(start)[0] == points[0] and len(coords(start)) < len(points) / 4
    assert start.attrs['stroke-width'] == '3' and echo.attrs['stroke-width'] == '1'
    assert start.attrs['data-ink-owner'] == echo.attrs['data-ink-owner'] == 'rim'
    assert main_path.attrs['d'] != echo.attrs['d']


def test_straight_line_wobble_is_normal_bounded_and_contains_fine_tremor():
    spec = {'weight': 2, 'seed': 9, 'strokes': [
        {'id': 'line', 'points': [[0, 0], [300, 0]], 'pressure': False}]}
    points = coords(paths(spec)[0])
    assert points[0][0] == 0 and points[-1][0] == 300
    assert all(a[0] < b[0] for a, b in zip(points, points[1:]))
    assert max(abs(y) for _, y in points) < 1.1
    slopes = [b[1] - a[1] for a, b in zip(points, points[1:])]
    assert sum(a * b < 0 for a, b in zip(slopes, slopes[1:])) > 15


def test_bezier_paths_follow_the_controls_and_finish_at_the_endpoint():
    handle = paths()[3]
    points = coords(handle)
    assert points[0][0] == pytest.approx(90, abs=1)
    assert points[-1][1] == pytest.approx(55, abs=1)
    assert max(x for x, _ in points) > 119
    assert all(math.isfinite(value) for point in points for value in point)


@pytest.mark.parametrize('change', [
    {'seed': True}, {'seed': -1}, {'seed': 2**32}, {'seed': 1.5}, {'weight': 2.5}, {'weight': True},
    {'strokes': []}, {'extra': 1}, {'strokes': [None]}, {'strokes': [{'id': 'bad id'}]},
    {'strokes': [{'id': 'a', 'points': [[0, 0], [0, 0]]}]},
    {'strokes': [{'id': 'a', 'points': [[0, 0], [float('nan'), 1]]}]},
    {'strokes': [{'id': 'a', 'points': [[0, 0], [1, float('inf')]]}]},
    {'strokes': [{'id': 'a', 'points': [[0, 0], [10**400, 0]]}]},
    {'strokes': [{'id': 'a', 'start': [0, 0], 'segments': [{'type': 'Z'}]}]},
    {'strokes': [{'id': 'a', 'points': [[0, 0], [20, 0]], 'segments': []}]},
    {'strokes': [{'id': 'a', 'start': [0, 0], 'segments': [{'type': 'L', 'to': [2, 0], 'oops': 1}]}]},
    {'strokes': [{'id': 'a', 'points': [[0, 0], [20, 0]], 'closed': 1}]},
    {'strokes': [{'id': 'a', 'points': [[0, 0], [20, 0]], 'weight': 3}]},
    {'strokes': [{'id': 'a', 'points': [[0, 0], [20, 0]], 'weight': 1, 'second_pass': True}]},
    {'strokes': [{'id': 'a', 'points': [[0, 0], [1000000, 0]]}]},
])
def test_invalid_specs_are_refused(change):
    with pytest.raises(Refused):
        stroke.render(dict(SPEC, **change), INK)


def test_generated_ids_cannot_collide_with_user_ids_in_either_order():
    row = {'id': 'rim-start', 'points': [[0, 0], [40, 0]]}
    for rows in ([SPEC['strokes'][0], row], [row, SPEC['strokes'][0]]):
        with pytest.raises(Refused, match='unique'):
            stroke.render(dict(SPEC, strokes=rows), INK)


def test_command_uses_the_files_port_and_writes_the_same_bytes_twice(capsys):
    fake = FakeFiles({stylepacks.STYLES + '/test-ink/pack.json': INK_TEXT, '/spec.json': json.dumps(SPEC)})
    with files.use.bound(fake):
        for _ in range(2):
            assert main(['stroke', '/spec.json', '--out', '/ink.svg-fragment', '--json']) == 0
            result = json.loads(capsys.readouterr().out)['result']
            assert result['style'] == 'test-ink'
            assert fake.contents['/ink.svg-fragment'] == stroke.render(SPEC, INK)


@pytest.mark.parametrize('spec,style', [('[]', None), ('{', None), ('{}', None),
                                        (json.dumps(SPEC), 'flat')])
def test_usecase_refuses_before_writing(spec, style):
    fake = FakeFiles({'/spec.json': spec})
    with files.use.bound(fake), pytest.raises(Refused):
        usecase.run('/spec.json', '/out', style)
    assert '/out' not in fake.contents


def test_style_flag_can_select_the_pack_and_flat_cannot_generate_ink():
    fake = FakeFiles({stylepacks.STYLES + '/test-ink/pack.json': INK_TEXT,
                      '/spec.json': json.dumps({k: v for k, v in SPEC.items() if k != 'style'})})
    with files.use.bound(fake):
        assert usecase.run('/spec.json', '/out', 'test-ink').fragment == stroke.render(SPEC, INK)
    with pytest.raises(Refused, match='ink pack'):
        stroke.render(SPEC, stylepack.FLAT)


def test_test_pack_is_not_listed_or_validated_as_an_installed_style():
    slugs = public_styles()
    assert [pack.slug for pack in stylepacks.list_styles()] == slugs
    assert [check.name for check in stylepacks.validate_all()] == ['styles/' + slug for slug in slugs]


def test_fractional_width_classes_survive_serialization_exactly():
    from dataclasses import replace
    for width in (1.234567890123, 0.000000123456789):
        pack = replace(INK, weights=(width,))
        spec = {'weight': width, 'strokes': [{'id': 'line', 'points': [[0, 0], [20, 0]], 'pressure': False}]}
        path = svg.parse('<g>' + stroke.render(spec, pack) + '</g>').children[0]
        assert float(path.attrs['stroke-width']) == width
        assert 'e' not in path.attrs['stroke-width']


def test_installed_copy_generates_identical_fragments_in_separate_processes(tmp_path):
    import os
    import shutil
    import subprocess
    import sys
    installed = tmp_path / 'installed'
    shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns('__pycache__'))
    pack_dir = installed / 'styles/test-ink'
    pack_dir.mkdir()
    (pack_dir / 'pack.json').write_text(INK_TEXT)
    spec = tmp_path / 'spec.json'
    spec.write_text(json.dumps(SPEC))
    results = []
    for index in range(2):
        out = tmp_path / ('stroke-{}.svg-fragment'.format(index))
        env = dict(os.environ, PYTHONHASHSEED=str(index))
        completed = subprocess.run([sys.executable, str(installed / 'scripts/flat-svg-pictures.py'),
                                    'stroke', str(spec), '--out', str(out)],
                                   cwd=tmp_path, env=env, capture_output=True, text=True, timeout=30)
        assert completed.returncode == 0, completed.stderr
        results.append(out.read_bytes())
    assert results[0] == results[1] == stroke.render(SPEC, INK).encode()
    assert not list(installed.rglob('__pycache__'))
