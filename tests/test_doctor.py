"""doctor: the health rules (core) on their own, and the use case (app) with a fake bound to the system port."""
from flat_svg_pictures.app import doctor
from flat_svg_pictures.core import config, health
from flat_svg_pictures.port import system

SUPPORTED = tuple(config.MIN_PYTHON) + (0,)


class FakeSystem:
    def __init__(self, python=SUPPORTED, tools=None, versions=None):
        self._python = python
        self._tools = tools or {}
        self._versions = versions or {}

    def python_version(self):
        return self._python

    def platform(self):
        return 'TestOS-1.0'

    def find_tool(self, name):
        return self._tools.get(name)

    def tool_version(self, name):
        return self._versions.get(name, (999, 0))


def test_an_old_python_fails():
    facts = health.Facts(python=(3, 0, 0), platform='TestOS', tools={})
    checks = health.evaluate(facts, (3, 9), required=(), optional=())
    assert [check.status for check in checks] == [health.FAIL]
    assert not health.healthy(checks)


def test_a_missing_required_tool_fails_and_a_missing_optional_tool_warns():
    facts = health.Facts(python=(3, 12, 0), platform='TestOS', tools={'git': '/usr/bin/git'})
    checks = health.evaluate(facts, (3, 9), required=('make',), optional=('git', 'gh'))
    assert [(check.status, check.name) for check in checks] == [
        (health.OK, 'python'), (health.FAIL, 'make'), (health.OK, 'git'), (health.WARN, 'gh')]
    assert not health.healthy(checks)


def test_the_use_case_reads_its_facts_through_the_port():
    tools = {name: '/bin/' + name for name in config.REQUIRED_TOOLS + config.OPTIONAL_TOOLS}
    with system.use.bound(FakeSystem(tools=tools)):
        checks = doctor.run_doctor()
    assert health.healthy(checks)
    assert checks[0].name == 'python' and 'TestOS-1.0' in checks[0].detail


def test_a_tool_older_than_its_minimum_counts_as_missing():
    facts = health.Facts(python=(3, 12, 0), platform='TestOS', tools={'git': '/usr/bin/git', 'gh': '/usr/bin/gh'},
                         versions={'git': (2, 25, 1), 'gh': None})
    checks = health.evaluate(facts, (3, 9), required=('git',), optional=('gh',),
                             min_versions={'git': (2, 26), 'gh': (2, 0)})
    assert [(check.status, check.name) for check in checks] == [
        (health.OK, 'python'), (health.FAIL, 'git'), (health.WARN, 'gh')]
    assert checks[1].detail == '/usr/bin/git is 2.25.1; needs 2.26+' and 'cannot tell' in checks[2].detail


def test_the_use_case_asks_each_tool_with_a_minimum_for_its_version():
    tools = {name: '/bin/' + name for name in config.REQUIRED_TOOLS + config.OPTIONAL_TOOLS}
    old = {name: (0, 1) for name in config.MIN_TOOL_VERSIONS}
    with system.use.bound(FakeSystem(tools=tools, versions=old)):
        checks = doctor.run_doctor()
    assert all(check.status != health.OK for check in checks if check.name in config.MIN_TOOL_VERSIONS)


class FakeBrowser:
    def __init__(self, missing):
        self._missing = missing

    def missing(self):
        return self._missing

    def capture(self, shot):
        raise AssertionError('doctor never takes a screenshot')


def test_doctor_warns_when_the_optional_browser_is_missing():
    from flat_svg_pictures.port import browser
    tools = {name: '/bin/' + name for name in config.REQUIRED_TOOLS + config.OPTIONAL_TOOLS}
    with system.use.bound(FakeSystem(tools=tools)), browser.use.bound(FakeBrowser('Playwright is not installed')):
        checks = doctor.run_doctor()
    assert (checks[-1].status, checks[-1].name) == (health.WARN, 'browser') and health.healthy(checks)
    with system.use.bound(FakeSystem(tools=tools)), browser.use.bound(FakeBrowser('')):
        assert doctor.run_doctor()[-1].status == health.OK
