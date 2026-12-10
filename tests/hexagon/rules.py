"""Per-module rules: each takes (package, module name, syntax tree) and returns the module's violations.

The constants are the policy; the skill's references/architecture.md explains them. A static check cannot see
everything: names built at run time (getattr with a computed name, exec of a built string) get past it.
"""
from __future__ import annotations

import ast
from typing import List, Optional, Set

from .syntax import (LAYERS, Package, Violation, aliases, bound_names, called, chain, free_names, from_imports,
                     import_time, imports, layer, source, std)

# Layer -> the layers it may import. Dependencies point inward; adapters implement ports.
ALLOWED = {
    'core': {'core'},
    'port': {'core', 'port'},
    'adapters': {'core', 'port', 'adapters'},
    'app': {'core', 'port', 'app'},
    'cli': {'core', 'app', 'cli'},
}
INSIDE = ('core', 'app')  # the inside of the hexagon
# The standard library modules core/ and app/ may import, by their exact dotted names: computation without I/O...
PURE_MODULES = {'__future__', 'abc', 'ast', 'base64', 'collections', 'collections.abc', 'contextlib', 'copy', 'csv',
                'dataclasses', 'datetime', 'decimal', 'difflib', 'enum', 'fnmatch', 'fractions', 'functools',
                'hashlib', 'heapq', 'itertools', 'json', 'json.decoder', 'keyword', 'math', 'numbers', 'operator',
                'posixpath', 're', 'statistics', 'string', 'textwrap', 'typing', 'unicodedata', 'urllib.parse'}
# ...minus the functions of those modules that touch the file system, the process or the clock...
IO_FUNCTIONS = {
    'posixpath': {'exists', 'lexists', 'isfile', 'isdir', 'islink', 'ismount', 'getsize', 'getmtime', 'getatime',
                  'getctime', 'realpath', 'abspath', 'expanduser', 'expandvars', 'samefile', 'sameopenfile',
                  'samestat', 'relpath'},
    'contextlib': {'chdir', 'redirect_stdout', 'redirect_stderr'},
    'hashlib': {'file_digest'},
}
# ...plus single names from modules that are otherwise I/O.
PURE_NAMES = {'pathlib': {'PurePath', 'PurePosixPath', 'PureWindowsPath'}}
# Port modules only declare: Protocols, errors, dataclasses, enums and the Slot, with these calls at import.
DECLARATION_MODULES = {'__future__', 'abc', 'dataclasses', 'datetime', 'decimal', 'enum', 'typing'}
DECLARATION_CALLS = {'Slot', 'TypeVar', 'NewType', 'dataclass', 'field', 'frozenset', 'tuple', 'auto'}
BUILTIN_IO = {'open', 'input', 'exec', 'eval', 'compile', '__import__', 'breakpoint', 'globals', '__builtins__'}
CLOCK = {'datetime': {'now', 'today', 'utcnow'}, 'date': {'today'}}
PROCESS_MODULES = {'subprocess', 'multiprocessing', 'pty', 'webbrowser', 'ctypes'}
# Names that start programs on any receiver (asyncio, an event loop, the seam's own subprocess)...
PROCESS_NAMES = {'create_subprocess_exec', 'create_subprocess_shell', 'subprocess_exec', 'subprocess_shell',
                 'ProcessPoolExecutor', '_subprocess'}
# ...and those that do on os only (with os.exec* and os.spawn*), so a port method may be called fork.
OS_PROCESS_NAMES = {'system', 'popen', 'fork', 'forkpty', 'startfile', 'posix_spawn', 'posix_spawnp'}
SHELLS = {'sh', 'bash', 'zsh', 'dash', 'ksh', 'fish', 'cmd', 'cmd.exe', 'powershell', 'pwsh'}
USER_IO_MODULES = {'argparse', 'logging', 'warnings', 'getpass', 'readline', 'curses', 'tkinter', 'pdb', 'code'}
USER_IO_ATTRIBUTES = {'sys': {'stdout', 'stderr', 'stdin', 'argv', 'exit', '__stdout__', '__stderr__', '__stdin__'},
                      'builtins': {'print', 'input', 'exit', 'quit', 'breakpoint'}, 'os': {'write'},
                      'traceback': {'print_exc', 'print_exception', 'print_stack', 'print_tb'},
                      'pprint': {'pprint', 'pp'}}
CACHES = {'cache', 'lru_cache', 'cached_property'}
DUNDER_METHODS = {'__call__', '__enter__', '__exit__', '__aenter__', '__aexit__', '__iter__', '__next__', '__len__',
                  '__getitem__', '__contains__'}


# --- the rules -----------------------------------------------------------------------------------------------------

def rule_imports_point_inward(package: Package, name: str, tree: ast.Module) -> List[Violation]:
    kind, root = layer(package, name), package.composition_root
    allowed = ALLOWED.get(kind, set(LAYERS)) | ({'port', 'adapters'} if name == root else set())
    found = []
    for line, target, imported in imports(package, name, tree):
        origin = _origin(package, target, imported)
        if layer(package, target) in LAYERS and layer(package, target) not in allowed:
            found.append(Violation(name, line, '({}) imports {}'.format(kind, target)))
        elif target == root and name != root and imported != 'wire':
            found.append(Violation(name, line, 'imports {}; only wire() may be taken from the composition '
                                               'root'.format(imported or target)))
        elif layer(package, target) == 'root' and name != package.name and (
                target == package.name + '.__main__' or imported not in (None, '__version__')):
            found.append(Violation(name, line, 'imports {} from {}; the package root holds only the version'.format(
                imported, target)))
        elif origin and layer(package, origin) in LAYERS and layer(package, origin) not in allowed:
            found.append(Violation(name, line, '({}) imports {} from {}, which takes it from {}'.format(
                kind, imported, target, origin)))
    return found


def _origin(package: Package, module: str, name: Optional[str]) -> Optional[str]:
    """The package module that `module` itself imported `name` from: a re-export, such as a port slot in app/."""
    tree = package.trees.get(module)
    for node in ast.walk(tree) if tree is not None and name else ():
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if (alias.asname or alias.name) == name:
                    return source(package, module, node, alias.name)
    return None


def rule_inside_does_no_io(package: Package, name: str, tree: ast.Module) -> List[Violation]:
    if layer(package, name) not in INSIDE:
        return []
    found = []
    for line, target, imported in imports(package, name, tree):
        if target.split('.')[0] == package.name or imported in PURE_NAMES.get(target, ()):
            continue
        if target not in PURE_MODULES:
            found.append(Violation(name, line, 'imports {}, not a pure module: use it in an adapter behind a port '
                                               'and pass the values in'.format(target)))
        elif imported == '*':
            found.append(Violation(name, line, 'imports * from {}; import the names you use'.format(target)))
        elif imported and (imported in IO_FUNCTIONS.get(target, ()) or package.is_module(target, imported)
                           and target + '.' + imported not in PURE_MODULES):
            found.append(Violation(name, line, 'imports {}.{}, which does I/O or is a module outside the '
                                               'allowlist'.format(target, imported)))
    found += _io_attributes(package, name, tree) + _clock(name, tree)
    found += [Violation(name, node.lineno, 'uses {}'.format(node.id)) for node in free_names(tree, BUILTIN_IO)]
    return found


def _io_attributes(package: Package, name: str, tree: ast.Module) -> List[Violation]:
    """Attribute chains from an imported module that reach an I/O function (`posixpath.exists`) or a module outside
    the allowlist (`json.codecs`, `posixpath.os`, and `urllib.request` after `import urllib.parse`)."""
    holders = {alias.asname or alias.name.split('.')[0]: alias.name if alias.asname else alias.name.split('.')[0]
               for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names
               if alias.name in PURE_MODULES}
    found = []
    for node in (item for item in ast.walk(tree) if isinstance(item, ast.Attribute)):
        path = chain(node)
        module = holders.get(path[0]) if path else None
        for step in path[1:-1]:
            module = module + '.' + step if module and module + '.' + step in PURE_MODULES else None
        if module and (path[-1] in IO_FUNCTIONS.get(module, ()) or package.is_module(module, path[-1])
                       and module + '.' + path[-1] not in PURE_MODULES):
            found.append(Violation(name, node.lineno, 'uses {}.{}'.format(module, path[-1])))
    return found


def _clock(name: str, tree: ast.Module) -> List[Violation]:
    """datetime.now(), date.today() and their aliases, called or referenced: pass the time in instead."""
    owners = {local: imported for _, local, imported in from_imports(tree, 'datetime') if imported in CLOCK}
    modules = aliases(tree, 'datetime')
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Attribute):
            continue
        owner = node.value
        kind = owners.get(owner.id) if isinstance(owner, ast.Name) else None
        if isinstance(owner, ast.Attribute) and isinstance(owner.value, ast.Name) and owner.value.id in modules:
            kind = owner.attr if owner.attr in CLOCK else None
        if kind and node.attr in CLOCK[kind]:
            found.append(Violation(name, node.lineno, 'reads the clock ({}.{}); pass the time in'.format(kind,
                                                                                                      node.attr)))
    return found


def rule_ports_only_declare(package: Package, name: str, tree: ast.Module) -> List[Violation]:
    if layer(package, name) != 'port' or name == package.slot_module:
        return []
    found = [Violation(name, line, 'imports {}'.format(target)) for line, target, _ in imports(package, name, tree)
             if target.split('.')[0] != package.name and std(target) not in DECLARATION_MODULES]
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            found.append(Violation(name, node.lineno, 'defines {}(); behaviour belongs in an adapter'.format(
                node.name)))
        elif isinstance(node, ast.ClassDef):
            found += _declaring_class(name, node)
        elif not isinstance(node, (ast.Import, ast.ImportFrom, ast.Assign, ast.AnnAssign, ast.Expr)) or (
                isinstance(node, ast.Expr) and not isinstance(node.value, ast.Constant)):
            found.append(Violation(name, node.lineno, 'runs code at import; a port only declares'))
    found += [Violation(name, node.lineno, 'defines a lambda; behaviour belongs in an adapter')
              for node in ast.walk(tree) if isinstance(node, ast.Lambda)]
    found += [Violation(name, node.lineno, 'calls {}() at import; a port only declares'.format(called(node)))
              for node in import_time(tree) if isinstance(node, ast.Call) and called(node) not in DECLARATION_CALLS]
    found += [Violation(name, node.lineno, 'uses {}'.format(node.id)) for node in free_names(tree, BUILTIN_IO)]
    return found


def is_protocol(node: ast.ClassDef) -> bool:
    return any(getattr(base, 'id', getattr(base, 'attr', '')) == 'Protocol' for base in node.bases)


def _declaring_class(name: str, node: ast.ClassDef) -> List[Violation]:
    """A Protocol whose methods are stubs, or a class (error, dataclass, enum) without methods."""
    found = []
    for item in node.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            stub = all(isinstance(part, ast.Pass) or (isinstance(part, ast.Expr) and isinstance(
                part.value, ast.Constant)) for part in item.body)
            if not is_protocol(node) or not stub:
                found.append(Violation(name, item.lineno, '{}.{}() has a body; a port declares stubs only'.format(
                    node.name, item.name)))
    return found


def rule_only_the_seam_starts_programs(package: Package, name: str, tree: ast.Module) -> List[Violation]:
    """Also run over the launcher. adapters/process.py refuses shell text at run time, whatever the spelling."""
    if name == package.process_seam:
        return []
    found = [Violation(name, line, 'imports {}{}'.format(target, '.' + str(imported) if private else ''))
             for line, target, imported in imports(package, name, tree)
             for private in [target == package.process_seam and (imported or '').startswith('_')]
             if std(target) in PROCESS_MODULES or private or (target == package.process_seam
                                                              and layer(package, name) != 'adapters')]
    os_names = aliases(tree, 'os')
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module in ('os', 'asyncio', 'concurrent.futures'):
            found += [Violation(name, node.lineno, 'imports {}.{}'.format(node.module, alias.name))
                      for alias in node.names if alias.name in PROCESS_NAMES | OS_PROCESS_NAMES | {'*'}
                      or alias.name.startswith(('exec', 'spawn'))]
        elif isinstance(node, ast.Attribute) and (node.attr in PROCESS_NAMES or _on_os(node.value, os_names) and (
                node.attr in OS_PROCESS_NAMES or node.attr.startswith(('exec', 'spawn')))):
            found.append(Violation(name, node.lineno, 'uses {}'.format(node.attr)))
        elif isinstance(node, ast.Call):
            found += _shell_call(name, node)
    return found


def _on_os(node: ast.AST, os_names: Set[str]) -> bool:
    """`os` under any alias, or reached through another module (`shutil.os`)."""
    return isinstance(node, ast.Name) and node.id in os_names or isinstance(node, ast.Attribute) and node.attr == 'os'


def _shell_call(name: str, node: ast.Call) -> List[Violation]:
    """shell=True (also through **{...}) on a call into subprocess or the seam, a shell with -c (or -lc, /c,
    -Command) in a literal argv, or a process module imported by name."""
    found = []
    runs = called(node) in ('run', 'Popen', 'call', 'check_call', 'check_output')
    for keyword in node.keywords:
        named = keyword.arg == 'shell' and not (
            isinstance(keyword.value, ast.Constant) and keyword.value.value is False)
        spread = keyword.arg is None and isinstance(keyword.value, ast.Dict) and any(
            isinstance(key, ast.Constant) and key.value == 'shell' for key in keyword.value.keys)
        if runs and (named or spread):
            found.append(Violation(name, node.lineno, 'passes shell='))
    first = node.args[0] if node.args else None
    words = [item.value for item in first.elts[:2] if isinstance(item, ast.Constant) and isinstance(
        item.value, str)] if isinstance(first, (ast.List, ast.Tuple)) else []
    if len(words) == 2 and words[0].replace('\\', '/').split('/')[-1] in SHELLS and (words[1].lower() in (
            '/c', '-command') or words[1][:1] == '-' and words[1][1:].isalpha() and 'c' in words[1]):
        found.append(Violation(name, node.lineno, 'runs shell text ({} {})'.format(words[0], words[1])))
    module = str(first.value) if isinstance(first, ast.Constant) else ''
    if called(node) in ('import_module', '__import__') and std(module) in PROCESS_MODULES:
        found.append(Violation(name, node.lineno, 'imports {}'.format(module)))
    return found


def rule_only_the_cli_talks_to_the_user(package: Package, name: str, tree: ast.Module) -> List[Violation]:
    if layer(package, name) in ('cli', 'root'):
        return []
    found = [Violation(name, line, 'imports {}'.format(target)) for line, target, _ in imports(package, name, tree)
             if std(target) in USER_IO_MODULES]
    for module, attributes in sorted(USER_IO_ATTRIBUTES.items()):
        found += [Violation(name, line, 'imports {}.{}'.format(module, imported))
                  for line, _, imported in from_imports(tree, module) if imported in attributes]
        names = aliases(tree, module)
        found += [Violation(name, node.lineno, 'uses {}.{}'.format(module, node.attr)) for node in ast.walk(tree)
                  if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
                  and node.value.id in names and node.attr in attributes]
    callees = {id(node.func) for node in ast.walk(tree) if isinstance(node, ast.Call)}
    found += [Violation(name, node.lineno, ('calls {}()' if id(node) in callees else 'uses {}').format(node.id))
              for node in free_names(tree, USER_IO_ATTRIBUTES['builtins'])]
    return found


def rule_slots_are_used_at_call_time(package: Package, name: str, tree: ast.Module) -> List[Violation]:
    """A slot read at import (module level, class body, default value, decorator) or cached keeps the real adapter
    even after a test binds a fake; binding a slot anywhere but the composition root bypasses it."""
    found = []
    if layer(package, name) in ('core', 'app', 'adapters'):
        found += [Violation(name, line, 'imports a slot ({}) by name; call <port>.use() inside functions'.format(
            target)) for line, target, imported in imports(package, name, tree)
            if layer(package, target) == 'port' and imported == 'use']
        found += [Violation(name, node.lineno, 'calls {}() at import time'.format(called(node)))
                  for node in import_time(tree) if isinstance(node, ast.Call) and called(node) == 'use']
        found += [Violation(name, node.lineno, '{}() caches what use() returns; call <port>.use() each time'.format(
            node.name)) for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and any(called(item) in CACHES for item in node.decorator_list)
            and any(isinstance(item, ast.Call) and called(item) == 'use' for item in ast.walk(node))]
    if name not in (package.composition_root, package.slot_module):
        found += [Violation(name, node.lineno, 'binds a slot; only cli/wiring.py binds adapters')
                  for node in ast.walk(tree) if isinstance(node, ast.Call) and called(node) == 'bind'
                  and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Attribute)
                  and node.func.value.attr == 'use']
    return found


RULES = (rule_imports_point_inward, rule_inside_does_no_io, rule_ports_only_declare,
         rule_only_the_seam_starts_programs, rule_only_the_cli_talks_to_the_user, rule_slots_are_used_at_call_time)


def violations(package: Package) -> List[Violation]:
    """Every rule over every module, after the modules that do not parse."""
    return list(package.broken) + [found for name, tree in sorted(package.trees.items()) for rule in RULES
                                   for found in rule(package, name, tree)]
