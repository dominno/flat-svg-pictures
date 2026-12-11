"""digest: record and check a sha256 manifest of generated pictures and their inputs."""
import json

from flat_svg_pictures.app import digest
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.port import clock


class FakeClock:
    def now(self):
        return '2026-01-02T03:04:05Z'


def setup(tmp_path):
    (tmp_path / 'out').mkdir()
    (tmp_path / 'out' / 'a.svg').write_text('<svg/>', encoding='utf-8')
    (tmp_path / 'tokens.css').write_text('--a: #fff;', encoding='utf-8')
    return str(tmp_path / 'out')


def test_the_use_case_writes_then_checks_with_the_clock_only_in_the_manifest(tmp_path):
    folder = setup(tmp_path)
    with clock.use.bound(FakeClock()):
        written = digest.run(folder, ['../tokens.css'], True, 'digest.json')
    manifest = json.loads((tmp_path / 'out' / 'digest.json').read_text(encoding='utf-8'))
    assert written.status == 'CURRENT' and manifest['generated'] == '2026-01-02T03:04:05Z'
    assert list(manifest['files']) == ['a.svg'] and list(manifest['inputs']) == ['../tokens.css']
    assert digest.run(folder, [], False, 'digest.json').status == 'CURRENT'


def test_the_command_reports_stale_inputs_and_changed_outputs(tmp_path, capsys):
    folder = setup(tmp_path)
    assert main(['digest', folder, '--input', str(tmp_path / 'tokens.css'), '--write']) == 0
    (tmp_path / 'tokens.css').write_text('--a: #000;', encoding='utf-8')
    assert main(['digest', folder, '--json']) == 1
    assert json.loads(capsys.readouterr().out.split('\n', 1)[1])['status'] == 'STALE'
    assert main(['digest', folder, '--input', str(tmp_path / 'tokens.css'), '--write']) == 0
    (tmp_path / 'out' / 'a.svg').write_text('<svg />', encoding='utf-8')
    assert main(['digest', folder]) == 1
    assert 'CHANGED' in capsys.readouterr().out


def test_checking_without_a_manifest_fails(tmp_path, capsys):
    assert main(['digest', setup(tmp_path)]) == 1
    assert '--write' in capsys.readouterr().err


def test_a_corrupt_measured_report_is_refused_instead_of_crashing(tmp_path, capsys):
    folder = setup(tmp_path)
    (tmp_path/'out'/'digest.json').write_text(json.dumps({'files':{}, 'inputs':{}, 'look':{'ok':'yes'}}))
    assert main(['digest',folder,'--json']) == 4
    assert 'manifest look' in json.loads(capsys.readouterr().out)['message']
