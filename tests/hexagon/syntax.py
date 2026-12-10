"""The helper package as syntax trees, and what every rule reads from them: imports, bound names, the code that
runs at import. Nothing here imports or runs the code it reads."""
from __future__ import annotations

import ast
from dataclasses import dataclass
from typing import Callable, FrozenSet, Iterator, List, Mapping, NamedTuple, Optional, Set, Tuple

LAYERS = ('core', 'port', 'adapters', 'app', 'cli')


class Violation(NamedTuple):
    module: str  # the dotted module name, or a file name outside the package
    line: int  # 0 when the violation is about the whole module
    message: str

    def __str__(self) -> str:
        return '{}:{} {}'.format(self.module, self.line, self.message)


def no_module(module: str, attribute: str) -> bool:
    return False


@dataclass(frozen=True)
class Package:
    """A helper package as syntax trees. `is_module(module, attribute)` says whether an attribute of a standard
    library module is itself a module: the tests ask Python, the audit (which imports nothing) uses a list."""

    name: str
    trees: Mapping[str, ast.Module]  # dotted module name -> syntax tree
    packages: FrozenSet[str] = frozenset()  # the module names that are packages (an __init__.py)
    broken: Tuple[Violation, ...] = ()  # modules that do not parse
    is_module: Callable[[str, str], bool] = no_module

    @property
    def composition_root(self) -> str:
        return self.name + '.cli.wiring'  # the one module outside adapters that names adapters

    @property
    def process_seam(self) -> str:
        return self.name + '.adapters.process'  # the one module that starts programs

    @property
    def slot_module(self) -> str:
        return self.name + '.port.binding'  # the Slot itself, the only port module with behaviour


def module_name(path: str) -> str:
    """'pkg/core/text.py' -> 'pkg.core.text'; 'pkg/__init__.py' -> 'pkg'."""
    parts = path[:-len('.py')].split('/')
    return '.'.join(parts[:-1] if parts[-1] == '__init__' else parts)


def build(name: str, sources: Mapping[str, str], is_module: Callable[[str, str], bool] = no_module) -> Package:
    """The package from {path relative to the folder that holds it ('pkg/core/text.py'): source text}."""
    trees, packages, broken = {}, set(), []
    for path, text in sorted(sources.items()):
        module = module_name(path)
        try:
            trees[module] = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError) as problem:
            broken.append(Violation(module, getattr(problem, 'lineno', None) or 0, 'does not parse: {}'.format(
                getattr(problem, 'msg', None) or problem)))
            continue
        if path.endswith('/__init__.py'):
            packages.add(module)
    return Package(name, trees, frozenset(packages), tuple(broken), is_module)


def layer(package: Package, module: str) -> str:
    parts = module.split('.')
    if parts[0] != package.name:
        return 'outside'
    if len(parts) > 1 and parts[1] in LAYERS:
        return parts[1]
    return 'cli' if module == package.name + '.__main__' else 'root'


def source(package: Package, name: str, node: ast.ImportFrom, imported: str) -> str:
    """The module `from ... import imported` reads in module `name`: relative imports resolved, and a name imported
    from a package resolved to its submodule when there is one."""
    target = node.module or ''
    if node.level:
        base = (name if name in package.packages else name.rsplit('.', 1)[0]).split('.')
        target = '.'.join(base[:len(base) - node.level + 1] + ([node.module] if node.module else []))
    submodule = target + '.' + imported
    return submodule if submodule in package.trees else target


def imports(package: Package, name: str, tree: ast.AST) -> Iterator[Tuple[int, str, Optional[str]]]:
    """(line, module, imported name or None) for every import."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name, None
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                yield node.lineno, source(package, name, node, alias.name), alias.name


def std(module: str) -> str:
    """The top-level package, as the allowlists of other layers name modules."""
    return module.split('.')[0]


def aliases(tree: ast.AST, module: str) -> Set[str]:
    """Names bound to `module` in this file: `import os as o` gives {'o'}; `import os.path` gives {'os'}."""
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {alias.asname or alias.name.split('.')[0] for alias in node.names
                      if alias.name == module or alias.name.startswith(module + '.')}
    return names


def from_imports(tree: ast.AST, module: str) -> List[Tuple[int, str, str]]:
    """(line, local name, imported name) for `from module import x as y`."""
    return [(node.lineno, alias.asname or alias.name, alias.name) for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module == module and not node.level for alias in node.names]


def bound_names(tree: ast.AST) -> Set[str]:
    """Every name the file binds itself: arguments, assignments, loops, imports, definitions."""
    bound = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            bound.add(node.id)
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            bound |= {(alias.asname or alias.name).split('.')[0] for alias in node.names}
    return bound


def free_names(tree: ast.AST, names: Set[str]) -> Iterator[ast.Name]:
    """The uses of these builtin names in a file that does not bind them itself."""
    local = bound_names(tree)
    return (node for node in ast.walk(tree) if isinstance(node, ast.Name) and node.id in names - local)


def import_time(tree: ast.Module) -> Iterator[ast.AST]:
    """Nodes evaluated when the module is imported: everything except function bodies (decorators and default
    values included, since they run at definition)."""
    stack: List[ast.AST] = list(tree.body)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            stack.extend(getattr(node, 'decorator_list', []) + node.args.defaults
                         + [default for default in node.args.kw_defaults if default is not None])
            continue
        yield node
        stack.extend(ast.iter_child_nodes(node))


def called(call: ast.AST) -> str:
    """The name a call (or a decorator) calls: `f(...)` and `x.f(...)` give 'f'."""
    func = call.func if isinstance(call, ast.Call) else call
    return func.id if isinstance(func, ast.Name) else getattr(func, 'attr', '?')


def chain(node: ast.AST) -> List[str]:
    """['urllib', 'request', 'urlopen'] for the attribute `urllib.request.urlopen`; [] for anything else."""
    parts: List[str] = []
    while isinstance(node, ast.Attribute):
        parts.insert(0, node.attr)
        node = node.value
    return [node.id] + parts if parts and isinstance(node, ast.Name) else []
