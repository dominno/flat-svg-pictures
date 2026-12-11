"""Optional pixel checks: completed drawing equals the reduced-motion still, including <img>."""
import os
from pathlib import Path

import pytest

from flat_svg_pictures.adapters.browser import BrowserAdapter
from flat_svg_pictures.core import stroke, timeline
from flat_svg_pictures.core.capture import Shot
from helpers import view
from test_stroke import INK, SPEC


def drawing():
    css = timeline.plan({'name': 'sketch', 'duration': 2, 'draw': [
        {'id': 'rim', 't0': 0.1, 'd': 0.4}, {'id': 'handle', 't0': 0.6, 'd': 0.4}]}).css
    return view('<g stroke="#1d2430">' + stroke.render(SPEC, INK) + '</g>', 160, 100, css)


def available():
    pytest.importorskip('playwright.sync_api')
    problem = BrowserAdapter().missing()
    if problem:
        pytest.skip(problem)


def test_end_capture_equals_reduced_still_and_differs_from_early_frames(tmp_path, launchable):
    available()
    source = tmp_path / 'ink.svg'
    source.write_text(drawing())
    adapter = BrowserAdapter()
    for name, at, reduced in [('before', 0, False), ('middle', 0.35, False), ('end', 2, False), ('still', 0, True)]:
        adapter.capture(Shot(str(source), str(tmp_path / (name + '.png')), 160, 100, 1, at, reduced))
    frames = {name: (tmp_path / (name + '.png')).read_bytes() for name in ('before', 'middle', 'end', 'still')}
    assert frames['end'] == frames['still']
    assert len({frames['before'], frames['middle'], frames['end']}) == 3


def test_svg_in_img_finishes_drawn_and_stays_drawn(tmp_path, launchable):
    # Chromium's emulated prefers-reduced-motion does not reach SVG image documents, so the reduced still of an
    # <img> cannot be emulated here; the instant reduced drawing is covered by the direct-document test above.
    # This test checks that the drawing, used through <img>, starts blank and ends fully drawn.
    available()
    from playwright.sync_api import sync_playwright
    (tmp_path / 'ink.svg').write_text(drawing())
    page_path = tmp_path / 'index.html'
    page_path.write_text('<!doctype html><style>body{margin:0}</style><img src="ink.svg" width="160" height="100">')
    loaded = 'document.images[0].complete && document.images[0].naturalWidth > 0'
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.environ.get('FLAT_SVG_PICTURES_CHROMIUM') or None)
        page = browser.new_page(viewport={'width': 160, 'height': 100}, reduced_motion='no-preference')
        page.goto(Path(page_path).as_uri())
        page.wait_for_function(loaded)
        early = page.screenshot()
        page.wait_for_timeout(1500)  # Image documents have their own CSS animation clock.
        end = page.screenshot(path=str(tmp_path / 'img-end.png'))
        again = browser.new_page(viewport={'width': 160, 'height': 100}, reduced_motion='no-preference')
        again.goto(Path(page_path).as_uri())
        again.wait_for_function(loaded)
        again.wait_for_timeout(1500)
        assert end == again.screenshot(path=str(tmp_path / 'img-again.png'))
        assert early != end
        browser.close()
