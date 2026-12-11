"""The browser port: optional (Playwright with Chromium). When it is missing, capture says "not run" and fails;
it never passes silently."""
import sys

import pytest

from flat_svg_pictures.adapters.browser import BrowserAdapter
from flat_svg_pictures.core.capture import Shot
from flat_svg_pictures.port import browser


class FakeBrowser:
    def __init__(self, missing=''):
        self.shots = []
        self._missing = missing

    def missing(self):
        return self._missing

    def capture(self, shot):
        if self._missing:
            raise browser.BrowserUnavailable('not run: ' + self._missing)
        self.shots.append(shot)
        return 1234


def test_the_wiring_binds_an_adapter_with_the_port_s_methods():
    adapter = browser.use()
    declared = [name for name in vars(browser.Browser) if not name.startswith('_')]
    assert declared and all(hasattr(adapter, name) for name in declared)


def test_a_fake_bound_to_the_slot_is_what_runs():
    with browser.use.bound(FakeBrowser()):
        assert browser.use().capture(Shot('a.svg', 'a.png', 10, 10, 1, 0.0, False)) == 1234


def test_without_playwright_the_adapter_says_not_run(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, 'playwright', None)
    monkeypatch.setitem(sys.modules, 'playwright.sync_api', None)
    adapter = BrowserAdapter()
    assert 'pip install playwright' in adapter.missing()
    with pytest.raises(browser.BrowserUnavailable, match='not run'):
        adapter.capture(Shot(str(tmp_path / 'a.svg'), str(tmp_path / 'a.png'), 10, 10, 1, 0.0, False))
    assert not (tmp_path / 'a.png').exists()


def test_a_real_capture_writes_a_png_at_the_asked_time(tmp_path, launchable):
    pytest.importorskip('playwright.sync_api')
    if BrowserAdapter().missing():
        pytest.skip('Chromium for Playwright is not installed')
    source = tmp_path / 'a.svg'
    source.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="20" height="10" viewBox="0 0 20 10">'
                      '<rect width="20" height="10" fill="#c8a165"/></svg>', encoding='utf-8')
    written = BrowserAdapter().capture(Shot(str(source), str(tmp_path / 'a.png'), 20, 10, 2, 0.5, False))
    data = (tmp_path / 'a.png').read_bytes()
    assert written == len(data) and data[:8] == b'\x89PNG\r\n\x1a\n'
    assert int.from_bytes(data[16:20], 'big') == 40  # 2x device pixels


def test_a_chromium_named_by_the_environment_must_exist(monkeypatch, tmp_path):
    pytest.importorskip('playwright.sync_api')
    monkeypatch.setenv('FLAT_SVG_PICTURES_CHROMIUM', str(tmp_path / 'no-such-chromium'))
    assert 'FLAT_SVG_PICTURES_CHROMIUM' in BrowserAdapter().missing()
    with pytest.raises(browser.BrowserUnavailable, match='not run'):
        BrowserAdapter().capture(Shot(str(tmp_path / 'a.svg'), str(tmp_path / 'a.png'), 10, 10, 1, 0.0, False))
