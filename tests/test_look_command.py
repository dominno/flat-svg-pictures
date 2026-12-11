"""CLI failure status, digest evidence, and pack/input freshness."""
import json
from flat_svg_pictures.cli.main import main
from helpers import view


def scene(tmp_path, body='<rect x="20" y="20" width="40" height="40" fill="#000000"/>'):
    (tmp_path/'tokens.css').write_text(':root {--dark:#000000; --light:#010101;}')
    (tmp_path/'a.svg').write_text(view(body,100,100))
    return str(tmp_path/'tokens.css')


def test_look_json_success_failure_and_empty_folder(tmp_path, capsys):
    tokens = scene(tmp_path)
    assert main(['look',str(tmp_path),'--tokens',tokens,'--json']) == 0
    report = json.loads(capsys.readouterr().out)
    assert report['ok'] and report['files'][str(tmp_path/'a.svg')]['measures']
    (tmp_path/'a.svg').write_text(view('<g class="zone"><rect width="100" height="100"/></g>',100,100))
    assert main(['look',str(tmp_path),'--tokens',tokens,'--json']) == 1
    assert not json.loads(capsys.readouterr().out)['ok']
    (tmp_path/'a.svg').unlink()
    assert main(['look',str(tmp_path),'--tokens',tokens]) == 1


def test_malformed_xml_and_unsupported_geometry_are_failures(tmp_path, capsys):
    tokens = scene(tmp_path)
    (tmp_path/'a.svg').write_text('<svg')
    assert main(['look',str(tmp_path),'--tokens',tokens,'--json']) == 1
    assert 'not well-formed' in capsys.readouterr().out


def test_digest_records_look_numbers_and_tracks_token_pack_and_svg_changes(tmp_path, capsys):
    tokens = scene(tmp_path)
    assert main(['digest',str(tmp_path),'--tokens',tokens,'--write','--json']) == 0
    recorded = json.loads((tmp_path/'digest.json').read_text())
    assert recorded['look']['ok']
    measures = recorded['look']['files'][str(tmp_path/'a.svg')]['measures']
    assert next(m['value'] for m in measures if m['name']=='subject_share') == .16
    assert any(path.endswith('styles/flat/pack.json') for path in recorded['inputs'])
    assert main(['digest',str(tmp_path),'--json']) == 0
    capsys.readouterr()
    (tmp_path/'tokens.css').write_text('--dark:#111111')
    assert main(['digest',str(tmp_path),'--json']) == 1
    report = json.loads(capsys.readouterr().out)
    assert report['status'] == 'STALE' and report['stale_inputs'] == [tokens]


def test_digest_records_failed_measures_and_returns_failure(tmp_path, capsys):
    tokens = scene(tmp_path, '')
    assert main(['digest',str(tmp_path),'--tokens',tokens,'--write','--json']) == 1
    recorded = json.loads((tmp_path/'digest.json').read_text())
    assert recorded['look']['ok'] is False
    assert main(['digest',str(tmp_path),'--json']) == 1


def test_digest_measurement_options_cannot_be_silently_ignored(tmp_path):
    tokens = scene(tmp_path)
    assert main(['digest',str(tmp_path),'--tokens',tokens]) == 4
    assert main(['digest',str(tmp_path),'--timeline','missing.json','--write']) == 4
