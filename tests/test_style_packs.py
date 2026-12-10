"""Style packs are data, and each poster policy gate is observable through the CLI."""
import json
import shutil
import subprocess
import sys

import pytest

from conftest import ROOT, SKILL
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core import lint
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.style_card import parse
from helpers import TOKENS, view

MANIFEST = dict(schema_version=1, id='local-poster', title='Local Poster', profile='poster', tokens='palette.css')
BACKGROUND = '<g data-plane="background" class="zone"><rect width="100" height="80" fill="#222222"/></g>'
SUBJECT = '<g data-plane="subject"><circle cx="50" cy="40" r="13" fill="#ffffff"/></g>'
FOREGROUND = '<g data-plane="foreground"/>'
GOOD = view(BACKGROUND + SUBJECT + FOREGROUND)
PALETTE = {'background': '#222222', 'subject': '#ffffff'}


def write_local(tmp_path, card=None):
    target = tmp_path / 'poster.svg'
    target.write_text(GOOD, encoding='utf-8')
    manifest = tmp_path / 'style.json'
    manifest.write_text(json.dumps(MANIFEST if card is None else card), encoding='utf-8')
    (tmp_path / 'palette.css').write_text(':root{--ink:#222222;--paper:#ffffff;}', encoding='utf-8')
    return target, manifest


@pytest.mark.parametrize('bad', [
    {'schema_version': 2}, {'schema_version': True}, {'id': 'not/a-style'}, {'profile': 'film'},
    {'tokens': '../palette.css'}, {'tokens': 'not-a-palette.py'}, {'unexpected': 'extra'},
    {'profile': ['poster']}, {'tokens': 'HTTPS:palette.css'}, {'title': ' '},
])
def test_bad_manifest_is_refused(bad):
    with pytest.raises(Refused):
        parse(json.dumps({**MANIFEST, **bad}))


def test_a_duplicate_version_key_is_refused():
    with pytest.raises(Refused, match='duplicate field'):
        parse('{"schema_version": 1, "schema_version": 2}')


@pytest.mark.parametrize('markup,rule', [
    (view(BACKGROUND + SUBJECT), 'poster-planes'),
    (view(SUBJECT + BACKGROUND + FOREGROUND), 'poster-planes'),
    (view(BACKGROUND + SUBJECT + FOREGROUND + FOREGROUND), 'poster-planes'),
    (view(BACKGROUND + '<g>' + SUBJECT + '</g>' + FOREGROUND), 'poster-planes'),
    (view(BACKGROUND + '<g data-plane="subject"/>' + FOREGROUND), 'poster-plane-empty'),
    (view(BACKGROUND + SUBJECT + FOREGROUND + '<circle cx="10" cy="10" r="4" fill="#ffffff"/>'),
     'poster-unplaced'),
    (GOOD.replace('data-view=', 'data-other='), 'poster-view'),
    (GOOD.replace('fill="#ffffff"', 'fill="#ff1100"'), 'colour'),
    (GOOD.replace('<circle', '<circle stroke="#222222"'), 'stroke'),
    (GOOD.replace('</g>', '<linearGradient id="depth"/></g>', 1), 'flat'),
])
def test_poster_does_not_pass_wrong_planes_or_relax_shared_rules(markup, rule):
    assert rule in {f.rule for f in lint.check_files({'art.svg': markup}, PALETTE, 'poster')}


def test_the_legacy_profile_has_no_new_plane_requirement():
    diagram = view('<rect width="44" height="32" rx="6" fill="#ffffff"/>')
    assert lint.check_files({'diagram.svg': diagram}, PALETTE) == []
    assert 'poster-planes' in {f.rule for f in lint.check_files({'diagram.svg': diagram}, PALETTE, 'poster')}


def test_a_project_local_style_is_data_and_uses_its_own_palette(tmp_path, capsys, monkeypatch):
    folder = tmp_path / 'pack'
    folder.mkdir()
    target, card = write_local(folder)
    monkeypatch.chdir(tmp_path)
    assert main(['lint', str(target), '--style', 'pack/style.json', '--strict', '--json']) == 0
    assert json.loads(capsys.readouterr().out)['ok']
    (folder / 'palette.css').write_text(':root{--ink:#222222;}', encoding='utf-8')
    assert main(['lint', str(target), '--style', str(card), '--strict', '--json']) == 1
    assert json.loads(capsys.readouterr().out)['findings'][0]['rule'] == 'colour'


def test_cli_refuses_conflicting_selection_and_does_not_fall_back(tmp_path, capsys, monkeypatch):
    target, card = write_local(tmp_path)
    monkeypatch.setattr(sys, 'argv', [sys.argv[0], '--json'])
    with pytest.raises(SystemExit) as exc:
        main(['lint', str(target), '--style', str(card), '--tokens', TOKENS, '--json'])
    assert exc.value.code == 2
    assert json.loads(capsys.readouterr().out)['error'] == 'usage'
    assert main(['lint', str(target), '--style', 'missing-style', '--json']) == 1
    assert not json.loads(capsys.readouterr().out)['ok']


@pytest.mark.parametrize('name,filename',[('neon-cel','night-shift.svg'), ('linen-print','last-tram.svg')])
def test_each_builtin_works_from_a_copy_without_the_repository(tmp_path, name, filename):
    installed = tmp_path / 'skill'
    shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns('__pycache__'))
    local = tmp_path / filename
    shutil.copyfile(ROOT / 'examples' / 'posters' / name / filename, local)
    launcher = installed / 'scripts' / 'flat-svg-pictures.py'
    result = subprocess.run([sys.executable, str(launcher), 'lint', str(local), '--style', name, '--strict', '--json'],
                            cwd=tmp_path, capture_output=True, text=True, timeout=60, check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout)
    assert report['files'] == 1 and report['ok'] and not report['findings']
