"""Packs are read via files, including installed-copy commands and doctor failures."""
import json
import os
import shutil
import subprocess
import sys

import pytest

from conftest import SKILL
from flat_svg_pictures.app import doctor, lint, stylepacks
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.port import files
from helpers import TOKENS, view, public_styles
from test_files_port import FakeFiles
from test_stylepack import BASE


def flat_text():
    return (SKILL / 'styles/flat/pack.json').read_text()


def test_loader_uses_the_files_port_and_does_not_cache():
    folder = '/packs'
    fake = FakeFiles({folder + '/sample/pack.json': json.dumps(BASE)})
    with files.use.bound(fake):
        assert stylepacks.load('sample', folder).title == 'Sample'
        fake.contents[folder + '/sample/pack.json'] = json.dumps(dict(BASE, title='Changed'))
        assert stylepacks.load('sample', folder).title == 'Changed'
        assert [p.slug for p in stylepacks.list_styles(folder)] == ['sample']


@pytest.mark.parametrize('slug', ['../flat', '/flat', 'flat/other', 'Flat', '', 'flat\\other'])
def test_loader_rejects_path_traversal_before_reading(slug):
    with files.use.bound(FakeFiles()), pytest.raises(Refused, match='slug'):
        stylepacks.load(slug)


def test_slug_must_match_its_folder(tmp_path):
    folder = tmp_path / 'wrong'
    folder.mkdir()
    (folder / 'pack.json').write_text(json.dumps(BASE))
    with pytest.raises(Refused, match='slug'):
        stylepacks.load('wrong', str(tmp_path))
    checks = stylepacks.validate_all(str(tmp_path))
    assert all(c.status == 'fail' for c in checks)


def test_doctor_checks_every_pack_and_keeps_reporting_after_a_bad_pack():
    folder = '/packs'
    fake = FakeFiles({folder + '/flat/pack.json': flat_text(), folder + '/bad/pack.json': '{',
                      folder + '/sample/pack.json': json.dumps(BASE)})
    with files.use.bound(fake):
        checks = [c for c in doctor.run_doctor(folder) if c.name.startswith('styles/')]
    assert [(c.name, c.status) for c in checks] == [
        ('styles/bad/pack.json', 'fail'), ('styles/flat', 'ok'), ('styles/sample', 'ok')]
    assert 'JSON' in checks[0].detail


def test_doctor_reports_missing_flat_and_missing_styles_folder(tmp_path):
    assert stylepacks.validate_all(str(tmp_path))[0].status == 'fail'
    assert 'missing default' in stylepacks.validate_all(str(tmp_path))[0].detail
    checks = stylepacks.validate_all(str(tmp_path / 'absent'))
    assert checks[0].name == 'styles' and checks[0].status == 'fail'


def test_doctor_also_validates_nested_pack_files():
    fake = FakeFiles({'/packs/flat/pack.json': flat_text(), '/packs/deep/sample/pack.json': json.dumps(BASE)})
    with files.use.bound(fake):
        checks = stylepacks.validate_all('/packs')
    assert [(c.name, c.status) for c in checks] == [
        ('styles/deep/sample/pack.json', 'fail'), ('styles/flat', 'ok')]


def test_lint_uses_the_selected_file_profile_instead_of_builtin_defaults():
    selected = dict(BASE, rules={'radius': False}, limits={'max_inks': 0})
    fake = FakeFiles({'/packs/sample/pack.json': json.dumps(selected),
                      '/svg/p.svg': view('<rect width="40" height="20" fill="#c99a62"/>')})
    with files.use.bound(fake):
        report = lint.run('/svg', TOKENS, 'sample', '/packs')
    assert report.files == 1 and [f.rule for f in report.findings] == ['inks']


def test_list_styles_and_explain_need_neither_target_nor_tokens(capsys):
    assert main(['lint', '--list-styles', '--json']) == 0
    result = json.loads(capsys.readouterr().out)
    assert result['ok'] and [p['slug'] for p in result['styles']] == public_styles()
    assert public_styles() == [
        'assembly-line', 'drafting', 'flat', 'iso-diorama', 'line-cutaway', 'night-board', 'paper-cut', 'pictogram',
        'silkscreen', 'sketchnote', 'sticker', 'toy-tycoon', 'transit-map', 'ui-glyph',
        'whiteboard']  # the flat style and the fourteen named styles
    assert main(['lint', '--explain', 'stroke', '--json']) == 0
    result = json.loads(capsys.readouterr().out)
    assert result['style'] == 'flat' and result['rule'] == 'stroke'
    assert result['pitfalls'][0]['fix']
    assert main(['lint', '--explain', 'stroke']) == 0
    text = capsys.readouterr().out
    assert all(label in text for label in ('Symptom:', 'Cause:', 'Fix:'))


def test_explain_uses_the_selected_pack_and_handles_missing_prose(capsys):
    fake = FakeFiles({stylepacks.STYLES + '/sample/pack.json': json.dumps(BASE)})
    with files.use.bound(fake):
        assert main(['lint', '--style', 'sample', '--explain', 'stroke']) == 0
    assert 'No pitfall text' in capsys.readouterr().out


def test_invalid_explain_rule_and_missing_pack_are_structured_failures(capsys):
    assert main(['lint', '--explain', 'typo', '--json']) == 4
    assert 'typo' in json.loads(capsys.readouterr().out)['message']
    assert main(['lint', '--style', 'absent', '--explain', 'stroke', '--json']) == 1
    assert not json.loads(capsys.readouterr().out)['ok']


def test_normal_lint_still_requires_target_and_tokens():
    for args in (['lint'], ['lint', 'p.svg'], ['lint', '--tokens', TOKENS]):
        with pytest.raises(SystemExit) as stopped:
            main(args)
        assert stopped.value.code == 2


def test_default_and_explicit_flat_have_identical_cli_bytes(tmp_path, capsys):
    target = tmp_path / 'p.svg'
    target.write_text(view('<rect width="40" height="20" fill="#123456"/>'))
    for suffix in ([], ['--json']):
        assert main(['lint', str(target), '--tokens', TOKENS] + suffix) == 1
        default = capsys.readouterr()
        assert main(['lint', str(target), '--tokens', TOKENS, '--style', 'flat'] + suffix) == 1
        assert capsys.readouterr() == default


def test_cli_checks_root_style_mismatch(tmp_path, capsys):
    target = tmp_path / 'p.svg'
    target.write_text(view('').replace('data-view="test"', 'data-style="ink"'))
    assert main(['lint', str(target), '--tokens', TOKENS, '--json']) == 1
    result = json.loads(capsys.readouterr().out)
    assert [f['rule'] for f in result['findings']] == ['style']


def test_installed_copy_loads_packs_from_outside_the_repository(tmp_path):
    installed = tmp_path / 'installed' / 'flat-svg-pictures'
    shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns('__pycache__'))
    launcher = str(installed / 'scripts/flat-svg-pictures.py')
    env = {key: value for key, value in os.environ.items() if key != 'PYTHONDONTWRITEBYTECODE'}
    for args, field in [(['lint', '--list-styles', '--json'], 'styles'),
                        (['lint', '--explain', 'stroke', '--json'], 'pitfalls')]:
        result = subprocess.run([sys.executable, launcher] + args, cwd=tmp_path, env=env,
                                capture_output=True, text=True, timeout=60)
        assert result.returncode == 0, result.stderr
        data = json.loads(result.stdout)
        assert data['ok'] and data[field]
    result = subprocess.run([sys.executable, launcher, 'doctor', '--json'], cwd=tmp_path, env=env,
                            capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stderr
    checks = json.loads(result.stdout)['checks']
    assert any(c['name'] == 'styles/flat' and c['status'] == 'ok' for c in checks)
    assert not list(installed.rglob('__pycache__'))
