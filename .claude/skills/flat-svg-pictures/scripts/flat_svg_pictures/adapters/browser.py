"""Adapter for the browser port: headless Chromium through Playwright, imported only when a method runs, so the
other commands work without it. FLAT_SVG_PICTURES_CHROMIUM may name a Chromium (or headless_shell) binary to use
instead of the build Playwright downloads."""
from __future__ import annotations

import os
from pathlib import Path

from ..core.capture import Shot
from ..port.browser import BrowserUnavailable

INSTALL = 'python3 -m pip install playwright && python3 -m playwright install chromium'
ENVIRONMENT = 'FLAT_SVG_PICTURES_CHROMIUM'
# Pause every animation of the document (an SVG or an HTML page and the SVG inside it) at the given time.
PAUSE_AT = '''ms => { for (const a of document.getAnimations()) { a.pause(); a.currentTime = ms; } }'''


class BrowserAdapter:
    def missing(self) -> str:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return 'Playwright is not installed: ' + INSTALL
        chosen = os.environ.get(ENVIRONMENT)
        if chosen:
            return '' if os.path.isfile(chosen) else '{} names {}, which does not exist'.format(ENVIRONMENT, chosen)
        try:
            with sync_playwright() as driver:
                path = driver.chromium.executable_path
        except Exception as problem:  # the driver reports a missing browser in many ways
            return 'Playwright cannot start: {} ({})'.format(problem, INSTALL)
        if path and os.path.exists(path):
            return ''
        return 'Chromium for Playwright is missing: {} (or set {} to a Chromium binary)'.format(INSTALL, ENVIRONMENT)

    def capture(self, shot: Shot) -> int:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            raise BrowserUnavailable('not run: Playwright is not installed: ' + INSTALL)
        if not os.path.isfile(shot.source):
            raise BrowserUnavailable('not run: {} does not exist'.format(shot.source))
        problem = self.missing()
        if problem:
            raise BrowserUnavailable('not run: ' + problem)
        try:
            with sync_playwright() as driver:
                chromium = driver.chromium.launch(executable_path=os.environ.get(ENVIRONMENT) or None)
                page = chromium.new_page(viewport={'width': shot.width, 'height': shot.height},
                                         device_scale_factor=shot.scale,
                                         reduced_motion='reduce' if shot.reduced_motion else 'no-preference')
                page.goto(Path(os.path.abspath(shot.source)).as_uri())
                page.evaluate(PAUSE_AT, shot.at * 1000)
                os.makedirs(os.path.dirname(os.path.abspath(shot.out)), exist_ok=True)
                page.screenshot(path=shot.out)
                chromium.close()
        except Exception as problem:  # Playwright raises its own error types; report them as the port's error
            raise BrowserUnavailable('not run: the browser failed: {}'.format(str(problem).splitlines()[0]))
        return os.path.getsize(shot.out)
