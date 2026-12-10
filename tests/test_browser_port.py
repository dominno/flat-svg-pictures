"""The browser port: use cases reach it through its slot, so a fake can stand in for the real adapter."""
from flat_svg_pictures.port import browser


class FakeBrowser:
    def fetch(self, key):  # scaffold: give the fake the port's real methods
        return 'fake:' + key


def test_the_wiring_binds_an_adapter_with_the_port_s_methods():
    """Whichever adapter cli/wiring.py chooses, it has what the Browser Protocol declares."""
    adapter = browser.use()
    declared = [name for name in vars(browser.Browser) if not name.startswith('_')]
    assert declared and all(hasattr(adapter, name) for name in declared)


def test_a_fake_bound_to_the_slot_is_what_runs():
    with browser.use.bound(FakeBrowser()):
        assert browser.use().fetch('key') == 'fake:key'
