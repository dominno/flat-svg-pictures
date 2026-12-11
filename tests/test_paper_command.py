"""Seeded bounded texture generation, safe SVG and the installed command's file/token ports."""
import json
import shutil
import subprocess
import sys

import pytest

from conftest import SKILL
from flat_svg_pictures.app import paper as app
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core import colors, lint, paper, svg
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.port import files
from helpers import TOKENS
from test_files_port import FakeFiles

TONE = '#d8d1c3'


@pytest.mark.parametrize('kind', paper.KINDS)
@pytest.mark.parametrize('size', [(1, 1), (64, 48), (16384, 16384)])
def test_paper_is_deterministic_bounded_one_tone_safe_svg(kind, size):
    w, h = size
    rendered = paper.render(42, w, h, kind, TONE)
    assert rendered == paper.render(42, w, h, kind, TONE)
    root = svg.parse(rendered)
    elements = list(svg.walk(root))
    assert {e.tag for e in elements} <= {'svg', 'title', 'g', 'polygon', 'circle'}
    assert len(elements) <= paper.MAX_MARKS + 3
    assert {e.attrs['fill'] for e in elements if 'fill' in e.attrs} == {TONE}
    for element in elements:
        if element.tag == 'circle':
            x, y, r = (float(element.attrs[k]) for k in ('cx', 'cy', 'r'))
            assert r > 0 and -0.0001 <= x-r <= x+r <= w+0.0001
            assert -0.0001 <= y-r <= y+r <= h+0.0001
        elif element.tag == 'polygon':
            points = [tuple(map(int, point.split(','))) for point in element.attrs['points'].split()]
            assert all(0 <= x <= w and 0 <= y <= h for x, y in points)
    assert lint.check_files({'paper.svg': rendered}, {'paper-tone': TONE}) == []


@pytest.mark.parametrize('kind', paper.KINDS)
def test_seeds_change_marks_without_global_random_state(kind):
    first = paper.render(123, 640, 480, kind, TONE)
    paper.render(999, 640, 480, kind, TONE)
    assert first == paper.render(123, 640, 480, kind, TONE)
    assert first != paper.render(124, 640, 480, kind, TONE)
    assert 'data-seed="-1"' in paper.group(-1, 32, 32, kind, TONE)


@pytest.mark.parametrize('seed,w,h,kind,tone', [(True, 1, 1, 'grain', TONE), (1, 0, 1, 'grain', TONE),
                                               (1, 2, 16385, 'grain', TONE), (1, 1.5, 1, 'grain', TONE),
                                               (1, 1, 1, 'noise', TONE), (1, 1, 1, 'grain', '#ffffff80'),
                                               (1, 1, 1, 'grain', 'var(--paper-tone)')])
def test_invalid_generation_is_refused(seed, w, h, kind, tone):
    with pytest.raises(Refused):
        paper.render(seed, w, h, kind, tone)


def test_file_port_writes_new_svg_and_does_not_overwrite():
    fake = FakeFiles()
    with files.use.bound(fake):
        assert app.run(7, 96, 96, 'fibres', '/paper.svg', TOKENS) == '/paper.svg'
        before = fake.contents['/paper.svg']
        with pytest.raises(Refused, match='exists'):
            app.run(8, 96, 96, 'grain', '/paper.svg', TOKENS)
        assert fake.contents['/paper.svg'] == before


def test_cli_uses_custom_token_and_same_inputs_give_identical_files(tmp_path, capsys):
    tokens = tmp_path / 'tokens.json'
    tokens.write_text(json.dumps({'paper-tone': '#AABBCC'}))
    outputs = [tmp_path / 'a.svg', tmp_path / 'b.svg']
    for out in outputs:
        assert main(['paper', '--seed', '18', '--w', '200', '--h', '100', '--kind', 'grain',
                     '--tokens', str(tokens), '--out', str(out), '--json']) == 0
        assert json.loads(capsys.readouterr().out)['written'] == str(out)
    assert outputs[0].read_bytes() == outputs[1].read_bytes()
    assert 'fill="#aabbcc"' in outputs[0].read_text()
    assert lint.check_files({'paper.svg': outputs[0].read_text()}, colors.parse_tokens(tokens.read_text(), 'json')) == []


def test_cli_reports_missing_tone_and_invalid_size_without_writing(tmp_path, capsys):
    tokens = tmp_path / 'tokens.json'
    tokens.write_text('{"other":"#ffffff"}')
    out = tmp_path / 'paper.svg'
    args = ['paper', '--seed', '1', '--w', '10', '--h', '10', '--kind', 'grain', '--out', str(out), '--json']
    assert main(args + ['--tokens', str(tokens)]) == 4
    assert 'paper-tone' in json.loads(capsys.readouterr().out)['message']
    args[args.index('10')] = '0'
    assert main(args) == 4
    assert 'w and h' in json.loads(capsys.readouterr().out)['message']
    assert not out.exists()


def test_installed_copy_generates_without_repository_or_network(tmp_path):
    installed = tmp_path / 'installed'
    shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns('__pycache__'))
    out = tmp_path / 'paper.svg'
    run = subprocess.run([sys.executable, str(installed / 'scripts/flat-svg-pictures.py'), 'paper',
                          '--seed', '5', '--w', '256', '--h', '128', '--kind', 'halftone-bands', '--out', str(out)],
                         cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert run.returncode == 0, run.stderr
    assert out.read_text() == paper.render(5, 256, 128, 'halftone-bands', TONE)
