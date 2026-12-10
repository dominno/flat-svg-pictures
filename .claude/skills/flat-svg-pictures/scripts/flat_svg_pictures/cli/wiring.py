"""The composition root: bind each port to the adapter that implements it.

Only this module names adapters (tests/test_architecture.py checks it). Each slot gets a factory, usually the adapter
class, so an adapter is built when a command first uses it; give any other factory a return type
(`def _store() -> store.Store:`), so that the type checker compares what it builds with the port. To choose between
adapters (by an environment variable, say), decide here. To add a port, import its adapter class and its port module
above `# add-port: imports` and bind them above `# add-port: bindings`.
"""
from __future__ import annotations

from ..adapters.local_system import LocalSystem
from ..port import system
from ..adapters.files import FilesAdapter
from ..port import files
from ..adapters.tokens import TokensAdapter
from ..port import tokens
from ..adapters.browser import BrowserAdapter
from ..port import browser
from ..adapters.clock import ClockAdapter
from ..port import clock
# add-port: imports


def wire() -> None:
    system.use.bind(LocalSystem)
    files.use.bind(FilesAdapter)
    tokens.use.bind(TokensAdapter)
    browser.use.bind(BrowserAdapter)
    clock.use.bind(ClockAdapter)
    # add-port: bindings
