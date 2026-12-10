"""lint: a folder or one file against the style, motion and object rules."""
import json

from flat_svg_pictures.app import lint
from flat_svg_pictures.cli.main import main
from helpers import REDUCED, TOKENS, view

GOOD = view('<g class="body"><rect x="4" y="20" width="40" height="20" rx="4" fill="#c99a62"/></g>')
BAD = view('<rect x="4" y="20" width="40" height="20" rx="4" fill="#123456" stroke="#c99a62"/>')
LINEAR = view('<g class="s"><rect width="40" height="20" rx="4" fill="#c99a62"/></g>',
              style='.s { animation: k 2s linear infinite } @keyframes k { 0%, 100% { transform: translateX(0) } '
                    '50% { transform: translateX(4px) } } ' + REDUCED)


def test_the_use_case_reads_every_svg_in_the_folder(tmp_path):
    (tmp_path / 'good.svg').write_text(GOOD, encoding='utf-8')
    (tmp_path / 'sub').mkdir()
    (tmp_path / 'sub' / 'bad.svg').write_text(BAD, encoding='utf-8')
    report = lint.run(str(tmp_path), TOKENS)
    assert report.files == 2 and {f.rule for f in report.findings} == {'colour', 'stroke'}
    assert all(f.path == 'sub/bad.svg' for f in report.findings)


def test_the_command_passes_a_clean_file_and_fails_a_bad_one(tmp_path, capsys):
    (tmp_path / 'good.svg').write_text(GOOD, encoding='utf-8')
    (tmp_path / 'bad.svg').write_text(BAD, encoding='utf-8')
    assert main(['lint', str(tmp_path / 'good.svg'), '--tokens', TOKENS]) == 0
    assert main(['lint', str(tmp_path), '--tokens', TOKENS, '--json']) == 1
    report = json.loads(capsys.readouterr().out.split('\n', 1)[1])
    assert report['ok'] is False and report['errors'] == 2


def test_warnings_fail_only_with_strict(tmp_path):
    (tmp_path / 'linear.svg').write_text(LINEAR, encoding='utf-8')
    assert main(['lint', str(tmp_path), '--tokens', TOKENS]) == 0
    assert main(['lint', str(tmp_path), '--tokens', TOKENS, '--strict']) == 1


def test_an_empty_folder_is_a_failure_not_a_pass(tmp_path, capsys):
    assert main(['lint', str(tmp_path), '--tokens', TOKENS]) == 1
    assert 'no .svg' in capsys.readouterr().err
