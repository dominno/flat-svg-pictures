"""Test setup: import the helper package from the skill's scripts/ folder and wire its ports, as the launcher does."""
import sys
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / '.claude' / 'skills' / 'flat-svg-pictures'
SCRIPTS = SKILL / 'scripts'
PACKAGE = 'flat_svg_pictures'

sys.dont_write_bytecode = True  # keep __pycache__ out of the skill folder
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import flat_svg_pictures.cli  # noqa: E402,F401  (importing the CLI binds every port to its adapter)


@pytest.fixture
def chromium():
    """Optional rendering tests require a browser that can launch, including inside restricted workspaces."""
    pytest.importorskip('playwright.sync_api')
    from flat_svg_pictures.adapters.browser import BrowserAdapter
    from playwright.sync_api import Error, sync_playwright
    problem = BrowserAdapter().missing()
    if problem:
        pytest.skip(problem)
    with sync_playwright() as driver:
        try:
            browser = driver.chromium.launch(executable_path=os.environ.get('FLAT_SVG_PICTURES_CHROMIUM') or None)
        except Error as problem:
            pytest.skip('Chromium could not launch: ' + str(problem).splitlines()[0])
        yield browser
        browser.close()


@pytest.fixture
def launchable():
    """For tests that drive Playwright themselves: skip unless Chromium launches, and hold no browser open, because
    a second sync Playwright inside the `chromium` fixture's running loop would refuse to start."""
    pytest.importorskip('playwright.sync_api')
    from flat_svg_pictures.adapters.browser import BrowserAdapter
    from playwright.sync_api import Error, sync_playwright
    problem = BrowserAdapter().missing()
    if problem:
        pytest.skip(problem)
    with sync_playwright() as driver:
        try:
            driver.chromium.launch(executable_path=os.environ.get('FLAT_SVG_PICTURES_CHROMIUM') or None).close()
        except Error as problem:
            pytest.skip('Chromium could not launch: ' + str(problem).splitlines()[0])
