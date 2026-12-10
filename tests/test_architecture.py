"""The flat_svg_pictures package keeps its hexagonal layers.

The rules live in tests/hexagon/, shared file for file with the hexagonal-skill-creator's `audit` command: each reads
syntax trees and returns its violations, so nothing here imports the code to judge it. These tests run every rule and
whole-package check over the package; BAD_EXAMPLES and GOOD_EXAMPLES run each rule over small sources with the
message it must (or must not) produce, and the whole-package checks are tested on synthetic inputs, so a rule that
stops working fails too. Only the last tests import the package: every port is bound, its adapters have the port's
methods, and the process seam refuses shell text. The type checker in CI compares the signatures.
The rules are explained in .claude/skills/flat-svg-pictures/references/architecture.md, with what no static check can see.
"""
import ast
import importlib
import importlib.util
import inspect
import sys
import types

import pytest

from conftest import PACKAGE, SCRIPTS
from hexagon import checks
from hexagon.rules import (DUNDER_METHODS, RULES, rule_imports_point_inward, rule_inside_does_no_io,
                           rule_only_the_cli_talks_to_the_user, rule_only_the_seam_starts_programs,
                           rule_ports_only_declare, rule_slots_are_used_at_call_time, violations)
from hexagon.syntax import build, called, layer

ROOT = SCRIPTS / PACKAGE
LAUNCHER = SCRIPTS / 'flat-svg-pictures.py'
LIMITS = {'max_module_lines': 400, 'max_function_lines': 50,
          'max_port_methods': 7}


def is_module(module, attribute):
    """Whether module.attribute is a module, an imported one or a submodule (the rules ask only about the standard
    library modules they allow)."""
    try:
        value = getattr(importlib.import_module(module), attribute, None)
        if value is not None:
            return inspect.ismodule(value)
        return importlib.util.find_spec(module + '.' + attribute) is not None
    except (ImportError, ValueError):
        return False


SOURCES = {path.relative_to(SCRIPTS).as_posix(): path.read_text(encoding='utf-8') for path in ROOT.rglob('*.py')}
PKG = build(PACKAGE, SOURCES, is_module)
TREES = PKG.trees


def check(where, source, rule):
    return [str(found) for found in rule(PKG, '{}.{}.example'.format(PACKAGE, where), ast.parse(source))]


@pytest.mark.parametrize('rule', RULES, ids=lambda rule: rule.__name__)
def test_the_package_follows_the_rule(rule):
    found = [str(item) for name, tree in TREES.items() for item in rule(PKG, name, tree)]
    assert not found, '\n'.join(found)


def test_every_module_parses():
    assert not PKG.broken and len(TREES) == len(SOURCES)
    broken = build('demo', {'demo/__init__.py': '__version__ = "1"\n', 'demo/core/bad.py': 'def (:\n'})
    assert [item.module for item in violations(broken)] == ['demo.core.bad']


PORT = 'from ..port import system\n'
# (rule, layer, source, a fragment the violation must contain)
BAD_EXAMPLES = [
    (rule_imports_point_inward, 'core', 'from ..adapters import local_system', 'imports'),
    (rule_imports_point_inward, 'app', 'def run():\n    from ..adapters import local_system', 'imports'),
    (rule_imports_point_inward, 'app', 'from ..adapters.process import run', 'adapters.process'),
    (rule_imports_point_inward, 'cli', 'from .wiring import LocalSystem', 'composition root'),
    (rule_imports_point_inward, 'cli', 'import {}.cli.wiring as w'.format(PACKAGE), 'composition root'),
    (rule_imports_point_inward, 'app', 'from ..__main__ import main', 'imports'),
    (rule_imports_point_inward, 'app', 'from .. import local_system', 'package root'),
    (rule_inside_does_no_io, 'core', 'import os', 'imports os'),
    (rule_inside_does_no_io, 'app', 'from pathlib import Path', 'imports pathlib'),
    (rule_inside_does_no_io, 'core', 'import importlib', 'imports importlib'),
    (rule_inside_does_no_io, 'core', 'import requests', 'imports requests'),
    (rule_inside_does_no_io, 'core', 'import json.tool', 'imports json.tool'),
    (rule_inside_does_no_io, 'core', 'from posixpath import *', 'imports *'),
    (rule_inside_does_no_io, 'app', 'read = open', 'uses open'),
    (rule_inside_does_no_io, 'core', 'run = eval', 'uses eval'),
    (rule_inside_does_no_io, 'app', 'def f():\n    return getattr(__builtins__, "open")', '__builtins__'),
    (rule_inside_does_no_io, 'core', 'import posixpath\nhere = posixpath.abspath(".")', 'posixpath.abspath'),
    (rule_inside_does_no_io, 'core', 'import posixpath\nposixpath.os.system("x")', 'posixpath.os'),
    (rule_inside_does_no_io, 'app', 'import json\njson.codecs.open("x")', 'json.codecs'),
    (rule_inside_does_no_io, 'core', 'import urllib.parse\ndef f(u):\n    return urllib.request.urlopen(u)',
     'urllib.request'),
    (rule_inside_does_no_io, 'core', 'from posixpath import exists', 'posixpath.exists'),
    (rule_inside_does_no_io, 'core', 'from contextlib import chdir', 'contextlib.chdir'),
    (rule_inside_does_no_io, 'core', 'import hashlib\nhashlib.file_digest(f, "sha256")', 'hashlib.file_digest'),
    (rule_inside_does_no_io, 'core', 'from datetime import datetime\nstamp = datetime.now()', 'clock'),
    (rule_inside_does_no_io, 'core', 'from datetime import datetime as dt\nstamp = dt.now()', 'clock'),
    (rule_inside_does_no_io, 'core', 'import datetime\nstamp = datetime.date.today()', 'clock'),
    (rule_inside_does_no_io, 'core', 'from datetime import date\ndef f(clock=date.today):\n    return clock()',
     'clock'),
    (rule_ports_only_declare, 'port', 'import pathlib', 'imports pathlib'),
    (rule_ports_only_declare, 'port', 'def helper():\n    return 1', 'helper()'),
    (rule_ports_only_declare, 'port', 'class Reader:\n    @staticmethod\n    def read(path):\n        return path',
     'Reader.read()'),
    (rule_ports_only_declare, 'port', 'read = lambda path: path', 'lambda'),
    (rule_ports_only_declare, 'port', 'HOST = len("abc")', 'len()'),
    (rule_ports_only_declare, 'port', 'class Defaults:\n    HOST = len("abc")', 'len()'),
    (rule_ports_only_declare, 'port', 'TOOLS = {"read": open}', 'uses open'),
    (rule_ports_only_declare, 'port', 'from typing import Protocol\nclass P(Protocol):\n    def f(self):\n'
                                      '        return 1', 'P.f()'),
    (rule_ports_only_declare, 'port', 'for x in (1, 2):\n    pass', 'runs code'),
    (rule_only_the_seam_starts_programs, 'adapters', 'import subprocess', 'imports subprocess'),
    (rule_only_the_seam_starts_programs, 'adapters', 'import multiprocessing', 'imports multiprocessing'),
    (rule_only_the_seam_starts_programs, 'adapters', 'from os import system', 'os.system'),
    (rule_only_the_seam_starts_programs, 'adapters', 'from os import *', 'os.*'),
    (rule_only_the_seam_starts_programs, 'adapters', 'from os import execv', 'os.execv'),
    (rule_only_the_seam_starts_programs, 'adapters', 'import os as o\no.system("ls")', 'system'),
    (rule_only_the_seam_starts_programs, 'adapters', 'import os\nos.fork()', 'fork'),
    (rule_only_the_seam_starts_programs, 'adapters', 'import os\nos.spawnl(0, "ls")', 'spawnl'),
    (rule_only_the_seam_starts_programs, 'adapters', 'import shutil\nshutil.os.system("ls")', 'system'),
    (rule_only_the_seam_starts_programs, 'adapters', 'import importlib\nimportlib.import_module("subprocess")',
     'imports subprocess'),
    (rule_only_the_seam_starts_programs, 'adapters', 'from . import process\nprocess.run(["ls"], shell=True)',
     'shell='),
    (rule_only_the_seam_starts_programs, 'adapters', 'from . import process\nprocess.run(["ls"], **{"shell": 1})',
     'shell='),
    (rule_only_the_seam_starts_programs, 'adapters', 'from . import process\nprocess.run(["bash", "-lc", "ls"])',
     'shell text'),
    (rule_only_the_seam_starts_programs, 'adapters', 'from . import process\nprocess._subprocess.run(["ls"])',
     '_subprocess'),
    (rule_only_the_seam_starts_programs, 'adapters', 'from .process import _subprocess', '_subprocess'),
    (rule_only_the_seam_starts_programs, 'app', 'from ..adapters import process', 'adapters.process'),
    (rule_only_the_seam_starts_programs, 'adapters', 'import asyncio\nasyncio.create_subprocess_shell("ls")',
     'create_subprocess_shell'),
    (rule_only_the_seam_starts_programs, 'adapters', 'from concurrent.futures import ProcessPoolExecutor',
     'ProcessPoolExecutor'),
    (rule_only_the_seam_starts_programs, 'adapters', 'import ctypes', 'imports ctypes'),
    (rule_only_the_seam_starts_programs, 'adapters', 'import webbrowser', 'imports webbrowser'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'print("hello")', 'print()'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'say = print', 'uses print'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'exit(1)', 'exit()'),
    (rule_only_the_cli_talks_to_the_user, 'app', 'import sys as s\ns.stdout.write("hello")', 'sys.stdout'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import sys\nsys.exit("gh is missing")', 'sys.exit'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import sys\nsys.__stderr__.write("x")', 'sys.__stderr__'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'from sys import stdout', 'sys.stdout'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import sys\nwanted = sys.argv[1:]', 'sys.argv'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import logging', 'imports logging'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import warnings', 'imports warnings'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import getpass', 'imports getpass'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import pdb', 'imports pdb'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'token = input("Token: ")', 'input()'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import os\nos.write(1, b"x")', 'os.write'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import builtins\nbuiltins.print("x")', 'builtins.print'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import pprint\npprint.pprint({})', 'pprint.pprint'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import traceback\ntraceback.print_exc()', 'print_exc'),
    (rule_only_the_cli_talks_to_the_user, 'core', 'import argparse', 'imports argparse'),
    (rule_slots_are_used_at_call_time, 'app', PORT + 'probe = system.use()', 'import time'),
    (rule_slots_are_used_at_call_time, 'adapters', PORT + 'class S:\n    probe = system.use()', 'import time'),
    (rule_slots_are_used_at_call_time, 'app', PORT + 'def f(probe=system.use()):\n    return probe', 'import time'),
    (rule_slots_are_used_at_call_time, 'app', PORT + '@system.use()\ndef f():\n    return 1', 'import time'),
    (rule_slots_are_used_at_call_time, 'app', PORT + 'import functools\n@functools.lru_cache()\ndef probe():\n'
                                                     '    return system.use()', 'caches'),
    (rule_slots_are_used_at_call_time, 'app', 'from ..port.system import use', 'by name'),
    (rule_slots_are_used_at_call_time, 'adapters', PORT + 'system.use.bind(object)', 'binds'),
]
# (rule, layer, source): legitimate code no rule may refuse.
GOOD_EXAMPLES = [
    (rule_inside_does_no_io, 'core', 'def normalise(input):\n    return input.strip()'),
    (rule_inside_does_no_io, 'core', 'import re\ncompile = re.compile'),
    (rule_inside_does_no_io, 'core', 'from pathlib import PurePosixPath\nname = PurePosixPath("a/b").name'),
    (rule_inside_does_no_io, 'core', 'import posixpath\nname = posixpath.normpath("a/../b")'),
    (rule_inside_does_no_io, 'core', 'import collections.abc\nkind = collections.abc.Mapping'),
    (rule_inside_does_no_io, 'core', 'import json\nwrong = json.decoder.JSONDecodeError'),
    (rule_inside_does_no_io, 'core', 'import urllib.parse\nquoted = urllib.parse.quote("a b")'),
    (rule_inside_does_no_io, 'core', 'import csv\ndef rows(lines):\n    return list(csv.reader(lines))'),
    (rule_inside_does_no_io, 'app', PORT + 'def run():\n    return system.use().now()'),
    (rule_only_the_seam_starts_programs, 'adapters', 'def prompt(shell="zsh"):\n    return shell\nprompt(shell="sh")'),
    (rule_only_the_seam_starts_programs, 'adapters', 'from . import process\nprocess.run(["git", "status"])'),
    (rule_only_the_seam_starts_programs, 'app', PORT + 'def run(repo):\n    return system.use().fork(repo)'),
    (rule_ports_only_declare, 'port', 'from datetime import datetime\nfrom typing import Protocol\n\n\n'
                                      'class Clock(Protocol):\n    def now(self) -> datetime:\n        """Now."""'),
    (rule_ports_only_declare, 'port', 'from dataclasses import dataclass, field\nKINDS = frozenset({"a", "b"})\n\n\n'
                                      '@dataclass(frozen=True)\nclass Report:\n    kinds: tuple = field(default=())'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'def show(print):\n    return print'),
    (rule_only_the_cli_talks_to_the_user, 'adapters', 'import pprint\ntext = pprint.pformat({})'),
]


@pytest.mark.parametrize('rule, where, source, fragment', BAD_EXAMPLES)
def test_each_rule_catches_its_violation(rule, where, source, fragment):
    found = check(where, source, rule)
    assert any(fragment in item for item in found), found


@pytest.mark.parametrize('rule, where, source', GOOD_EXAMPLES)
def test_no_rule_refuses_legitimate_code(rule, where, source):
    assert not check(where, source, rule)


# --- whole-package checks, each run over the package and tested on synthetic input ----------------------------

def synthetic(**modules):
    """A package named demo from {dotted name under demo: source}; demo/__init__.py sets the version."""
    sources = {'demo/__init__.py': '__version__ = "1"\n'}
    sources.update({'demo/{}.py'.format(name.replace('.', '/')): text for name, text in modules.items()})
    return build('demo', sources)


def test_a_port_passed_on_by_a_use_case_is_still_a_port():
    package = synthetic(**{'port.store': '', 'app.x': 'from ..port import store',
                           'cli.x_cmd': 'from ..app.x import store'})
    found = rule_imports_point_inward(package, 'demo.cli.x_cmd', package.trees['demo.cli.x_cmd'])
    assert [item.message for item in found] == [
        '(cli) imports store from demo.app.x, which takes it from demo.port.store']


def test_every_module_sits_in_a_layer():
    assert not checks.strays(PKG), checks.strays(PKG)
    assert [item.module for item in checks.strays(synthetic(helpers=''))] == ['demo.helpers']


def test_root_package_holds_only_the_version():
    assert not checks.root_problems(PKG)
    bad = build('demo', {'demo/__init__.py': '__version__ = "1"\nif True:\n    from .adapters import x\n'})
    assert checks.root_problems(bad)
    assert checks.root_problems(build('demo', {'demo/__init__.py': '"""No version."""\n'}))
    assert checks.root_problems(build('demo', {'demo/__init__.py': '__version__ = "1"\nprint(__version__)\n'}))


def test_no_import_cycles():
    found = checks.import_cycles(PKG)
    assert not found, '\n'.join(map(str, found))
    assert checks.cycles({'a': ['b'], 'b': ['a']})
    assert checks.import_cycles(synthetic(**{'core.a': 'from . import b', 'core.b': 'from . import a'}))


def test_modules_and_functions_stay_small():
    sources = dict(SOURCES, **{LAUNCHER.name: LAUNCHER.read_text(encoding='utf-8')})
    found = checks.size_problems(sources, LIMITS['max_module_lines'], LIMITS['max_function_lines'])
    assert not found, '\n'.join(map(str, found))
    long_function = 'def f():\n' + '    x = 1\n' * LIMITS['max_function_lines']
    assert checks.size_problems({'big': long_function}, LIMITS['max_module_lines'], LIMITS['max_function_lines'])
    huge = 'x = 1\n' * (LIMITS['max_module_lines'] + 1)
    assert checks.size_problems({'huge': huge}, LIMITS['max_module_lines'], LIMITS['max_function_lines'])


def test_no_duplicated_function_bodies():
    found = checks.duplicated_bodies(TREES)
    assert not found, '\n'.join(map(str, found))


def test_the_duplicate_check_sees_renamed_copies_but_not_different_calls():
    one = 'def a(x):\n    y = x + 1\n    z = y * 2\n    w = z - 3\n    return w\n'
    two = 'def b(p):\n    q = p + 1\n    r = q * 2\n    s = r - 3\n    return s\n'
    assert checks.duplicated_bodies({'one': ast.parse(one), 'two': ast.parse(two)})
    three = 'def c(t):\n    a = parse(t)\n    b = profile(a)\n    c = render(b)\n    return c\n'
    four = 'def d(t):\n    a = load(t)\n    b = check(a)\n    c = report(b)\n    return c\n'
    assert not checks.duplicated_bodies({'three': ast.parse(three), 'four': ast.parse(four)})
    wrapped = 'def {}(path):\n    try:\n        handle = open(path)\n        return handle.read()\n' \
              '    except OSError:\n        return None\n'
    assert checks.duplicated_bodies({'five': ast.parse(wrapped.format('e')), 'six': ast.parse(wrapped.format('f'))})


def test_ports_stay_narrow():
    found = checks.wide_ports(PKG, LIMITS['max_port_methods'])
    assert not found, '\n'.join(map(str, found))
    stubs = ''.join('    def m{}(self): ...\n'.format(number) for number in range(LIMITS['max_port_methods']))
    wide = synthetic(**{'port.wide': 'from typing import Protocol\nclass A(Protocol):\n' + stubs
                        + 'class B(A, Protocol):\n    def extra(self): ...\n'})
    assert [item.message.split(':')[0] for item in checks.wide_ports(wide, LIMITS['max_port_methods'])] == ['B']


def test_the_entry_point_is_thin():
    found = checks.launcher_problems(PKG, LAUNCHER.name, ast.parse(LAUNCHER.read_text(encoding='utf-8')))
    assert not found, '\n'.join(map(str, found))
    bad = 'import os\nimport json\nfrom {}.cli import main\nos.system("x")\ndef run():\n    main()\n'
    found = ' | '.join(map(str, checks.launcher_problems(PKG, 'x.py', ast.parse(bad.format(PACKAGE)))))
    assert all(fragment in found for fragment in ('defines run', 'imports json', 'uses system')), found
    assert 'expected only' in str(checks.launcher_problems(PKG, 'x.py', ast.parse('import os\n')))


# --- ports and adapters at run time: the only tests that import the package ---------------------------------------
# The type checker in CI compares each adapter's signatures with its port through the typed Slot; these tests check
# that every port is bound and that each adapter class a binding names has the port's methods.

def protocols(module):
    return [value for value in vars(module).values() if inspect.isclass(value)
            and value.__module__ == module.__name__ and getattr(value, '_is_protocol', False)]


def methods(protocol):
    """The methods a Protocol declares, with those of the Protocols it extends. Properties and data members are left
    to the type checker, since an adapter may set them in __init__."""
    return sorted({name for klass in protocol.__mro__ if getattr(klass, '_is_protocol', False)
                   and klass.__module__ != 'typing' for name, value in vars(klass).items()
                   if (not name.startswith('_') or name in DUNDER_METHODS)
                   and isinstance(value, (types.FunctionType, staticmethod, classmethod))})


def resolve(namespace, node):
    if isinstance(node, ast.Attribute):
        return getattr(resolve(namespace, node.value), node.attr, None)
    return getattr(namespace, node.id, None) if isinstance(node, ast.Name) else None


def bindings(wiring, tree):
    """{port module name: [adapter classes]} from every `<port>.use.bind(...)` in the wiring, alternatives and
    `module.Class` included; a factory function names no class, and the type checker checks what it returns."""
    found = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and called(node) == 'bind' and isinstance(node.func, ast.Attribute) \
                and isinstance(node.func.value, ast.Attribute):
            classes = [resolve(wiring, item) for argument in node.args for item in ast.walk(argument)]
            found.setdefault(resolve(wiring, node.func.value.value).__name__, []).extend(
                item for item in classes if inspect.isclass(item))
    return found


def contract_problems(ports, bound):
    """{port module name: module}, bindings -> the ports without a bound slot and the methods adapters lack."""
    problems = []
    for name, module in sorted(ports.items()):
        if protocols(module) and (not hasattr(module, 'use') or name not in bound):
            problems.append('{}: a port needs a `use` Slot bound in cli/wiring.py'.format(name))
        problems += ['{} lacks {}.{}'.format(adapter.__name__, protocol.__name__, method)
                     for adapter in bound.get(name, []) for protocol in protocols(module)
                     for method in methods(protocol) if not any(method in vars(klass) for klass in adapter.__mro__)]
    return problems


def test_every_port_is_bound_to_adapters_with_its_methods():
    ports = {name: importlib.import_module(name) for name in TREES if layer(PKG, name) == 'port'}
    assert any(protocols(module) for module in ports.values())
    wiring = importlib.import_module(PKG.composition_root)
    problems = contract_problems(ports, bindings(wiring, TREES[PKG.composition_root]))
    assert not problems, '\n'.join(problems)


def test_the_contract_check_finds_unbound_ports_and_missing_methods():
    store, other = types.ModuleType('demo.port.store'), types.ModuleType('demo.port.other')
    exec(compile('from typing import Protocol\n'  # noqa: S102  (a fixed source, to build Protocols to test with)
                 'class Base(Protocol):\n    def fetch(self, key): ...\n'
                 'class Store(Base, Protocol):\n'
                 '    @property\n    def name(self): ...\n'
                 '    @staticmethod\n    def make(key): ...\n'
                 '    async def load(self, key): ...\n'
                 '    def __call__(self, key): ...\n', '<protocol>', 'exec'), vars(store))
    exec(compile('from typing import Protocol\nclass Other(Protocol):\n    def f(self): ...\n', '<other>', 'exec'),
         vars(other))
    store.use = other.use = object()

    class Full:
        name = 'full'
        make = staticmethod(lambda key: key)

        def fetch(self, key):
            return key

        async def load(self, key):
            return key

        def __call__(self, key):
            return key

    class Partial:
        name = 'partial'

    wiring = types.SimpleNamespace(store=store, Full=Full, adapters=types.SimpleNamespace(Partial=Partial))
    bound = bindings(wiring, ast.parse('def wire():\n    store.use.bind(Full if fast else adapters.Partial)\n'))
    assert bound == {'demo.port.store': [Full, Partial]}
    assert contract_problems({'demo.port.store': store, 'demo.port.other': other}, bound) == [
        'demo.port.other: a port needs a `use` Slot bound in cli/wiring.py', 'Partial lacks Base.fetch',
        'Partial lacks Store.__call__', 'Partial lacks Store.fetch', 'Partial lacks Store.load',
        'Partial lacks Store.make']


@pytest.mark.parametrize('argv, shell', [
    (['sh', '-c', 'ls'], True), (['/bin/bash', '-lc', 'ls'], True), (['/usr/bin/env', 'sh', '-c', 'ls'], True),
    (['CMD.EXE', '/c', 'dir'], True), (['pwsh', '-Command', 'ls'], True), (['sh'], True),
    (['bash', 'build.sh', '-c'], False), (['git', '-c', 'core.pager=cat', 'log'], False),
    ([sys.executable, '-c', 'pass'], False)])
def test_the_seam_refuses_shell_text_however_the_argv_is_built(argv, shell):
    process = importlib.import_module(PKG.process_seam)
    assert process.shell_text(argv) is shell
    if shell:
        with pytest.raises(ValueError, match='shell'):
            process.run(argv)
