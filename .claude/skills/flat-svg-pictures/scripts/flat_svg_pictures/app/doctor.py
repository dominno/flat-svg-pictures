"""Use case: doctor. Gather facts through the system and browser ports and judge them with the health rules."""
from __future__ import annotations

from typing import List, Tuple

from ..core import config, health
from ..port import browser, system
from . import stylepacks


def run_doctor(styles_folder: str = stylepacks.STYLES) -> List[health.Check]:
    probe = system.use()
    names: Tuple[str, ...] = tuple(config.REQUIRED_TOOLS) + tuple(config.OPTIONAL_TOOLS)
    minimum = getattr(config, 'MIN_TOOL_VERSIONS', {})  # a config.py older than the setting has none
    tools = {name: probe.find_tool(name) for name in names}
    facts = health.Facts(python=probe.python_version(), platform=probe.platform(), tools=tools,
                         versions={name: probe.tool_version(name) for name in minimum if tools.get(name)})
    checks = health.evaluate(facts, config.MIN_PYTHON, config.REQUIRED_TOOLS, config.OPTIONAL_TOOLS, minimum)
    return checks + stylepacks.validate_all(styles_folder) + [
        health.optional('browser', browser.use().missing(), 'Playwright with Chromium (capture)')]
