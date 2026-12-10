"""The tokens port: the adapter reads CSS or JSON token files; a fake stands in for it in use cases."""
import pytest

from flat_svg_pictures.adapters.tokens import TokensAdapter
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.port import tokens


class FakeTokens:
    def __init__(self, values):
        self.values = values

    def load(self, path):
        return dict(self.values)


def test_the_wiring_binds_an_adapter_with_the_port_s_methods():
    adapter = tokens.use()
    declared = [name for name in vars(tokens.Tokens) if not name.startswith('_')]
    assert declared and all(hasattr(adapter, name) for name in declared)


def test_a_fake_bound_to_the_slot_is_what_runs():
    with tokens.use.bound(FakeTokens({'a': '#ffffff'})):
        assert tokens.use().load('any') == {'a': '#ffffff'}


def test_the_adapter_reads_css_and_json(tmp_path):
    (tmp_path / 't.css').write_text(':root { --wood: #C8A165; }', encoding='utf-8')
    (tmp_path / 't.json').write_text('{"wood": {"$value": "#c8a165"}}', encoding='utf-8')
    assert TokensAdapter().load(str(tmp_path / 't.css')) == {'wood': '#c8a165'}
    assert TokensAdapter().load(str(tmp_path / 't.json')) == {'wood': '#c8a165'}


def test_the_adapter_refuses_missing_empty_and_broken_files(tmp_path):
    with pytest.raises(tokens.TokensUnavailable):
        TokensAdapter().load(str(tmp_path / 'none.css'))
    (tmp_path / 'empty.css').write_text(':root { --gap: 4px; }', encoding='utf-8')
    with pytest.raises(tokens.TokensUnavailable):
        TokensAdapter().load(str(tmp_path / 'empty.css'))
    (tmp_path / 'broken.json').write_text('{', encoding='utf-8')
    with pytest.raises(Refused):
        TokensAdapter().load(str(tmp_path / 'broken.json'))
