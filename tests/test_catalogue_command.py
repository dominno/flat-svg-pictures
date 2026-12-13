"""catalogue: the starter objects shipped in the skill (assets/catalogue), listed and copied into a project, recoloured
by token name to the project's palette."""
import json
import re

import pytest

from conftest import ROOT, SKILL
from flat_svg_pictures.app import catalogue as use_case
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core import catalogue, colors
from flat_svg_pictures.core import lint as lint_rules
from flat_svg_pictures.core.errors import Refused
from helpers import TOKENS

SHIPPED = SKILL / 'assets' / 'catalogue'
EXAMPLES = ROOT / 'examples' / 'catalogue'
DEFAULT = {'steel': '#8c9bb0', 'steel-shade': '#6d7c91', 'paper-light': '#ffffff', 'sign-ink': '#ffffff',
           'sign-prohibit': '#d64545', 'shadow': '#1d243029'}


def custom_tokens(tmp_path, drop=()):
    """The starter palette with every value changed (each RGB channel moved by a few steps), minus `drop`."""
    text = (SKILL / 'assets' / 'tokens.css').read_text(encoding='utf-8')

    def shift(match):
        digits = match.group(0)[1:]
        moved = ''.join('{:02x}'.format(abs(int(digits[i:i + 2], 16) - 3)) for i in (0, 2, 4))
        return '#' + moved + digits[6:]
    lines = [line for line in re.sub(r'#[0-9a-fA-F]{6,8}\b', shift, text).splitlines()
             if not any(line.strip().startswith('--{}:'.format(name)) for name in drop)]
    path = tmp_path / 'project-tokens.css'
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return path


# One source: the examples folder mirrors the shipped catalogue byte for byte.

def test_the_examples_catalogue_is_a_byte_identical_copy_of_the_shipped_one():
    shipped = sorted(path.name for path in SHIPPED.glob('*.svg'))
    assert len(shipped) == 67 and len({name.split('--')[0].replace('.svg', '') for name in shipped}) == 24
    assert sorted(path.name for path in EXAMPLES.glob('*.svg')) == shipped
    for name in shipped:
        assert (EXAMPLES / name).read_bytes() == (SHIPPED / name).read_bytes(), name


def test_the_shipped_catalogue_holds_only_svg_files_and_lints_clean_in_the_default_tokens(capsys):
    assert sorted({path.suffix for path in SHIPPED.iterdir()}) == ['.svg']
    assert main(['lint', str(SHIPPED), '--tokens', TOKENS]) == 0
    assert '0 error(s), 0 warning(s)' in capsys.readouterr().out


# Core: reverse map, recolouring, selection.

def test_the_reverse_map_lists_every_token_name_of_a_value():
    reverse = catalogue.reverse_map(DEFAULT)
    assert reverse['#8c9bb0'] == ('steel',) and reverse['#ffffff'] == ('paper-light', 'sign-ink')


def test_a_shared_value_is_settled_by_the_sign_group_and_recoloured_by_name():
    text = ('<svg><g class="body"><rect fill="#FFFFFF"/><rect fill="#8c9bb0"/></g>'
            '<g class="sign" data-sign="prohibit"><circle fill="#d64545"/><circle fill="#ffffff"/></g>'
            '<style>.a { fill: #6d7c91 }</style></svg>')
    project = dict(DEFAULT, **{'paper-light': '#fafafa', 'sign-ink': '#fffffe', 'steel': '#123456',
                               'steel-shade': '#234567', 'sign-prohibit': '#cc0000'})
    result = catalogue.recolour({'a.svg': text}, DEFAULT, project)['a.svg']
    assert result == ('<svg><g class="body"><rect fill="#fafafa"/><rect fill="#123456"/></g>'
                      '<g class="sign" data-sign="prohibit"><circle fill="#cc0000"/><circle fill="#fffffe"/></g>'
                      '<style>.a { fill: #234567 }</style></svg>')


def test_a_value_of_no_token_or_of_two_tokens_alike_is_refused_with_every_one_listed():
    default = dict(DEFAULT, **{'steel-light': '#8c9bb0'})
    text = '<svg><rect fill="#010203"/><rect fill="#8c9bb0"/><rect fill="#040506"/></svg>'
    with pytest.raises(Refused) as caught:
        catalogue.recolour({'a.svg': text}, default, default)
    message = str(caught.value)
    assert '#010203' in message and '#040506' in message
    assert '#8c9bb0' in message and 'steel, steel-light' in message


def test_tokens_the_project_lacks_are_refused_all_at_once():
    text = '<svg><rect fill="#8c9bb0"/><rect fill="#6d7c91"/><ellipse fill="#1d243029"/></svg>'
    project = {'steel': '#123456'}
    with pytest.raises(Refused, match=r'shadow, steel-shade'):
        catalogue.recolour({'a.svg': text}, DEFAULT, project)


def test_an_unknown_object_is_refused_with_close_names():
    assert catalogue.select(['lamp', 'gear'], ['gear', 'lamp', 'robot']) == ['lamp', 'gear']
    with pytest.raises(Refused, match=r"'lmap'.*lamp"):
        catalogue.select(['lmap'], ['gear', 'lamp', 'robot'])


def test_entries_group_the_base_file_and_its_state_files():
    base = ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="48" viewBox="0 0 64 48" role="img" '
            'data-object="box" data-state="idle" data-floor="40" data-origin="32"><title>Box</title>'
            '<desc>A box.</desc><metadata>{"states": {"idle": {"moves": false, "sign": ""}, '
            '"blocked": {"moves": false, "sign": "prohibit"}}}</metadata></svg>')
    state = base.replace('data-state="idle"', 'data-state="blocked"')
    [entry] = catalogue.entries({'box.svg': base, 'box--blocked.svg': state})
    assert (entry.name, entry.title, entry.desc, entry.canvas) == ('box', 'Box', 'A box.', (64, 48, 40, 32))
    assert entry.states == ('idle', 'blocked') and entry.files == ('box.svg', 'box--blocked.svg')


# Use case and command line.

def test_list_prints_each_shipped_object_with_its_title_desc_canvas_and_states(capsys):
    assert main(['catalogue', 'list']) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 24
    lamp = next(line for line in lines if line.startswith('lamp '))
    assert 'Lamp' in lamp and '96x96' in lamp and 'idle, blocked, working' in lamp and 'signal lamp' in lamp
    assert main(['catalogue', 'list', '--json']) == 0
    data = json.loads(capsys.readouterr().out)
    assert data['ok'] is True and len(data['objects']) == 24
    gauge = next(item for item in data['objects'] if item['name'] == 'gauge')
    assert gauge['states'] == ['idle', 'blocked', 'warning', 'working'] and gauge['title']
    assert len(gauge['canvas']) == 4 and gauge['desc']


def test_add_copies_the_base_and_state_files_unchanged(tmp_path, capsys):
    target = tmp_path / 'catalogue'
    assert main(['catalogue', 'add', 'lamp', 'crate', '--dir', str(target)]) == 0
    assert sorted(path.name for path in target.iterdir()) == ['crate.svg', 'lamp--blocked.svg',
                                                              'lamp--working.svg', 'lamp.svg']
    assert (target / 'lamp--blocked.svg').read_bytes() == (SHIPPED / 'lamp--blocked.svg').read_bytes()
    assert 'wrote 4 file(s)' in capsys.readouterr().out


def test_add_recolours_to_a_project_palette_that_then_lints_clean(tmp_path, capsys):
    project = custom_tokens(tmp_path)
    target = tmp_path / 'catalogue'
    assert main(['catalogue', 'add', 'lamp', 'gauge', 'server', '--dir', str(target), '--tokens', str(project),
                 '--json']) == 0
    assert json.loads(capsys.readouterr().out)['ok'] is True
    palette = colors.parse_tokens(project.read_text(encoding='utf-8'), 'css')
    texts = {path.name: path.read_text(encoding='utf-8') for path in target.glob('*.svg')}
    assert len(texts) == 11
    assert '#8c9bb0' not in texts['lamp.svg'] and palette['steel'] in texts['lamp.svg']
    assert [finding for finding in lint_rules.check_files(texts, palette) if finding.level != 'warning'] == []
    default = colors.parse_tokens((SKILL / 'assets' / 'tokens.css').read_text(encoding='utf-8'), 'css')
    assert lint_rules.check_files(texts, default) != []  # the old values are gone


def test_add_refuses_a_project_palette_without_a_needed_token_and_writes_nothing(tmp_path, capsys):
    project = custom_tokens(tmp_path, drop=('steel-shade', 'shadow'))
    target = tmp_path / 'catalogue'
    assert main(['catalogue', 'add', 'lamp', '--dir', str(target), '--tokens', str(project)]) == 4
    error = capsys.readouterr().err
    assert 'refused' in error and 'shadow, steel-shade' in error
    assert not target.exists()


def test_add_refuses_to_overwrite_without_force(tmp_path, capsys):
    target = tmp_path / 'catalogue'
    target.mkdir()
    (target / 'lamp--working.svg').write_text('mine', encoding='utf-8')
    assert main(['catalogue', 'add', 'lamp', '--dir', str(target)]) == 4
    error = capsys.readouterr().err
    assert 'lamp--working.svg' in error and '--force' in error and 'lamp.svg' not in error
    assert (target / 'lamp--working.svg').read_text(encoding='utf-8') == 'mine'
    assert not (target / 'lamp.svg').exists()
    assert main(['catalogue', 'add', 'lamp', '--dir', str(target), '--force']) == 0
    assert (target / 'lamp--working.svg').read_bytes() == (SHIPPED / 'lamp--working.svg').read_bytes()


def test_add_refuses_an_unknown_name_with_close_names(tmp_path, capsys):
    assert main(['catalogue', 'add', 'lmap', '--dir', str(tmp_path / 'c')]) == 4
    error = capsys.readouterr().err
    assert 'lmap' in error and 'lamp' in error
    assert not (tmp_path / 'c').exists()


def test_the_use_case_reads_through_the_files_port():
    names = [entry.name for entry in use_case.list_objects()]
    assert names == sorted(names) and 'robot' in names and len(names) == 24


def test_objects_md_lists_every_shipped_object():
    text = (SKILL / 'references' / 'objects.md').read_text(encoding='utf-8')
    section = text.split('## Starter catalogue', 1)[1].split('\n## ', 1)[0]
    listed = set(re.findall(r'`([a-z]+)`', section.split('| Object |', 1)[1]))
    assert listed == {entry.name for entry in use_case.list_objects()}
