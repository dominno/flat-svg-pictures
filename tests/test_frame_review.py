"""Technical checks never promote a visual draft or a stale review."""
import json

import pytest

from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core import frame_review as review


def header(width):
    # This fixture deliberately provides metadata only: the CLI checks headers and hashes, not PNG pixels.
    return b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR' + width.to_bytes(4, 'big') + b'\x00\x00\x00\x60' + b'\0'*9


def files(folder):
    for name, data in zip(review.ARTIFACTS, (b'<svg/>', header(1024), header(375))):
        (folder / name).write_bytes(data)


def decision(folder, status='approved', reviewer='Synthetic reviewer', note='Inspect all three files.'):
    path = folder / 'review.json'
    data = json.loads(path.read_text())
    path.write_text(json.dumps({**data, 'status': status, 'reviewer': reviewer, 'note': note}))


def cli(folder, capsys, draft=False):
    code = main(['review', str(folder), '--json'] + (['--draft'] if draft else []))
    text = capsys.readouterr().out
    return code, json.loads(text)


def test_draft_is_not_approval_and_never_overwrites(tmp_path, capsys):
    files(tmp_path)
    assert cli(tmp_path, capsys, True) == (0, dict(ok=True, approved=False, status='draft', changed=[]))
    original = (tmp_path/'review.json').read_bytes()
    assert cli(tmp_path, capsys)[0] == 1
    assert cli(tmp_path, capsys, True)[0] == 4
    assert (tmp_path/'review.json').read_bytes() == original


@pytest.mark.parametrize('name', review.ARTIFACTS)
def test_all_three_blobs_are_bound_to_decision(tmp_path, capsys, name):
    files(tmp_path)
    assert cli(tmp_path, capsys, True)[0] == 0
    decision(tmp_path)
    assert cli(tmp_path, capsys) == (0, dict(ok=True, approved=True, status='approved', changed=[]))
    p = tmp_path / name
    p.write_bytes(p.read_bytes()+b' revised')
    assert cli(tmp_path, capsys) == (1, dict(ok=False, approved=False, status='stale', changed=[name]))


def test_wrong_thumbnail_and_incomplete_verdict_fail(tmp_path, capsys):
    files(tmp_path)
    p=tmp_path/'thumbnail.png'
    p.write_bytes(header(400))
    assert cli(tmp_path, capsys, True)[0] == 4
    p.write_bytes(header(375))
    assert cli(tmp_path, capsys, True)[0] == 0
    decision(tmp_path, reviewer='  ')
    assert cli(tmp_path, capsys)[0] == 4
    decision(tmp_path, status='rejected')
    assert cli(tmp_path, capsys) == (1, dict(ok=False, approved=False, status='rejected', changed=[]))


def test_bundled_character_study_has_current_bytes_and_stays_a_draft(capsys):
    from conftest import ROOT

    study = ROOT / 'examples' / 'posters' / 'neon-cel' / 'character-study'
    assert cli(study, capsys) == (1, dict(ok=False, approved=False, status='draft', changed=[]))
