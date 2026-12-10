"""The files port: the adapter against a temporary folder, and a fake bound to the slot."""
import pytest

from flat_svg_pictures.adapters.files import FilesAdapter
from flat_svg_pictures.port import files


class FakeFiles:
    def __init__(self, contents=None):
        self.contents = dict(contents or {})

    def read_text(self, path):
        return self.contents[path]

    def read_bytes(self, path):
        return self.contents[path].encode('utf-8')

    def write_text(self, path, text):
        self.contents[path] = text

    def list_files(self, folder, patterns):
        return sorted(path[len(folder) + 1:] for path in self.contents if path.startswith(folder + '/'))

    def is_folder(self, path):
        return any(name.startswith(path + '/') for name in self.contents)

    def exists(self, path):
        return path in self.contents or self.is_folder(path)


def test_the_wiring_binds_an_adapter_with_the_port_s_methods():
    adapter = files.use()
    declared = [name for name in vars(files.Files) if not name.startswith('_')]
    assert declared and all(hasattr(adapter, name) for name in declared)


def test_a_fake_bound_to_the_slot_is_what_runs():
    with files.use.bound(FakeFiles({'a/b.svg': '<svg/>'})):
        assert files.use().list_files('a', ('*.svg',)) == ['b.svg']


def test_the_adapter_writes_reads_and_lists(tmp_path):
    adapter = FilesAdapter()
    adapter.write_text(str(tmp_path / 'deep' / 'x.svg'), 'ünïcode')
    adapter.write_text(str(tmp_path / 'a.svg'), '<svg/>')
    adapter.write_text(str(tmp_path / 'notes.txt'), 'n')
    assert adapter.read_text(str(tmp_path / 'deep' / 'x.svg')) == 'ünïcode'
    assert adapter.read_bytes(str(tmp_path / 'a.svg')) == b'<svg/>'
    assert adapter.list_files(str(tmp_path), ('*.svg',)) == ['a.svg', 'deep/x.svg']
    assert adapter.is_folder(str(tmp_path)) and not adapter.is_folder(str(tmp_path / 'a.svg'))
    assert adapter.exists(str(tmp_path / 'a.svg')) and not adapter.exists(str(tmp_path / 'b.svg'))


def test_the_adapter_reports_a_missing_file_or_folder_as_the_port_s_error(tmp_path):
    adapter = FilesAdapter()
    with pytest.raises(files.FilesUnavailable):
        adapter.read_text(str(tmp_path / 'none.svg'))
    with pytest.raises(files.FilesUnavailable):
        adapter.list_files(str(tmp_path / 'none'), ('*.svg',))
