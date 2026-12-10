"""Whole-package checks: every module in a layer, a package root that holds only the version, no import cycles,
small modules and functions, no duplicated bodies, narrow ports and a thin launcher that starts no program."""
from __future__ import annotations

import ast
import copy
from typing import Dict, List, Mapping, Sequence

from .rules import DUNDER_METHODS, is_protocol, rule_only_the_seam_starts_programs
from .syntax import Package, Violation, bound_names, imports, layer

MIN_DUPLICATE_STATEMENTS = 4


def strays(package: Package) -> List[Violation]:
    return [Violation(name, 0, 'sits outside core/, port/, adapters/, app/ and cli/') for name in sorted(package.trees)
            if layer(package, name) == 'root' and name != package.name]


def root_problems(package: Package) -> List[Violation]:
    """The package root holds the version and nothing else, anywhere in the file."""
    tree = package.trees.get(package.name)
    if tree is None:
        return [Violation(package.name, 0, 'has no __init__.py')]
    found = [Violation(package.name, node.lineno, 'the package root holds only the version') for node in ast.walk(tree)
             if isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef, ast.Call))]
    if not any(isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == '__version__'
               for node in tree.body):
        found.append(Violation(package.name, 0, 'sets no __version__'))
    return found


def cycles(edges: Mapping[str, Sequence[str]]) -> List[str]:
    done, found = set(), []

    def visit(name, stack):
        if name in stack:
            found.append(' -> '.join(stack[stack.index(name):] + [name]))
        elif name not in done:
            for target in edges.get(name, ()):
                visit(target, stack + [name])
            done.add(name)

    for name in sorted(edges):
        visit(name, [])
    return found


def import_cycles(package: Package) -> List[Violation]:
    edges = {name: sorted({target for _, target, _ in imports(package, name, tree) if target in package.trees})
             for name, tree in package.trees.items()}
    return [Violation(cycle.split(' -> ')[0], 0, 'import cycle: ' + cycle) for cycle in cycles(edges)]


def size_problems(sources: Mapping[str, str], max_module_lines: int, max_function_lines: int) -> List[Violation]:
    """{module or file name: text} -> the modules and functions over the limits."""
    too_long = []
    for name, text in sorted(sources.items()):
        lines = len(text.splitlines())
        if lines > max_module_lines:
            too_long.append(Violation(name, 0, '{} lines (max {})'.format(lines, max_module_lines)))
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                length = (node.end_lineno or node.lineno) - node.lineno + 1
                if length > max_function_lines:
                    too_long.append(Violation(name, node.lineno, '{}(): {} lines (max {})'.format(
                        node.name, length, max_function_lines)))
    return too_long


class _Anonymous(ast.NodeTransformer):
    """Rename the variables a function binds (not the names it calls), so copies that differ only in their local
    names compare equal while different calls stay different."""

    def __init__(self, local):
        self.local = local

    def visit_Name(self, node):
        return ast.copy_location(ast.Name(id='_' if node.id in self.local else node.id, ctx=node.ctx), node)

    def visit_arg(self, node):
        node.arg, node.annotation = '_', None
        return node


def duplicated_bodies(trees: Mapping[str, ast.Module]) -> List[Violation]:
    seen: Dict[str, str] = {}
    duplicates = []
    for name, tree in sorted(trees.items()):
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            body = node.body[1:] if ast.get_docstring(node) else node.body
            if sum(isinstance(part, ast.stmt) for statement in body for part in ast.walk(statement)) < (
                    MIN_DUPLICATE_STATEMENTS):  # nested statements count: a try or with block is a body too
                continue
            local = bound_names(ast.Module(body=body, type_ignores=[])) | {arg.arg for arg in node.args.args}
            anonymous = [_Anonymous(local).visit(copy.deepcopy(statement)) for statement in body]
            key = ast.dump(ast.Module(body=anonymous, type_ignores=[]))
            here = '{}.{}()'.format(name, node.name)
            if key in seen:
                duplicates.append(Violation(name, node.lineno, '{} repeats {}'.format(here, seen[key])))
            seen.setdefault(key, here)
    return duplicates


def protocol_members(classes: Mapping[str, ast.ClassDef], node: ast.ClassDef) -> List[str]:
    """The members a Protocol declares, with those of the Protocols it extends in the same module."""
    found = []
    for base in node.bases:
        if isinstance(base, ast.Name) and base.id in classes and base.id != node.name:
            found += protocol_members(classes, classes[base.id])
    found += [item.name for item in node.body if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
              and (not item.name.startswith('_') or item.name in DUNDER_METHODS)]
    return sorted(set(found))


def wide_ports(package: Package, limit: int) -> List[Violation]:
    """Interface segregation: a port's Protocol with more members than the limit."""
    found = []
    for name, tree in sorted(package.trees.items()):
        if layer(package, name) != 'port':
            continue
        classes = {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}
        for node in classes.values():
            members = protocol_members(classes, node) if is_protocol(node) else []
            if len(members) > limit:
                found.append(Violation(name, node.lineno, '{}: {} members (max {})'.format(node.name, len(members),
                                                                                         limit)))
    return found


def launcher_problems(package: Package, label: str, tree: ast.Module) -> List[Violation]:
    """The launcher only puts its folder on sys.path and calls the package's command line: it defines nothing,
    imports only os, sys and the cli, and starts no program (the first file that runs is under the seam rule too)."""
    found = [Violation(label, node.lineno, 'defines {}; the launcher only calls {}.cli'.format(node.name, package.name))
             for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    modules = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    if modules != {package.name + '.cli'}:
        found.append(Violation(label, 0, 'imports from {}; expected only {}.cli'.format(
            ', '.join(sorted(str(module) for module in modules)) or 'nothing', package.name)))
    found += [Violation(label, node.lineno, 'imports {}; the launcher imports only os, sys and {}.cli'.format(
        alias.name, package.name)) for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names
        if alias.name not in ('os', 'sys')]
    return found + rule_only_the_seam_starts_programs(package, label, tree)


def package_problems(package: Package, sizes: Mapping[str, str], limits: Mapping[str, int]) -> List[Violation]:
    """Every whole-package check: `sizes` holds the texts to measure, `limits` the house rules by name
    (max_module_lines, max_function_lines, max_port_methods)."""
    return (strays(package) + root_problems(package) + import_cycles(package)
            + size_problems(sizes, limits['max_module_lines'], limits['max_function_lines'])
            + duplicated_bodies(package.trees) + wide_ports(package, limits['max_port_methods']))
