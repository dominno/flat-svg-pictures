"""The clock port: only manifest timestamps read it, never the bytes of a picture."""
import re

from flat_svg_pictures.adapters.clock import ClockAdapter
from flat_svg_pictures.port import clock


class FakeClock:
    def now(self):
        return '2026-01-02T03:04:05Z'


def test_the_wiring_binds_an_adapter_with_the_port_s_methods():
    adapter = clock.use()
    declared = [name for name in vars(clock.Clock) if not name.startswith('_')]
    assert declared and all(hasattr(adapter, name) for name in declared)


def test_a_fake_bound_to_the_slot_is_what_runs():
    with clock.use.bound(FakeClock()):
        assert clock.use().now() == '2026-01-02T03:04:05Z'


def test_the_adapter_gives_utc_seconds():
    assert re.match(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$', ClockAdapter().now())
