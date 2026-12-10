"""The rules of the hexagonal layout, read from syntax trees: nothing here imports or runs the code it checks.

This package is shared file for file. Every repository the hexagonal-skill-creator makes runs it over its own helper
in tests/test_architecture.py (as tests/hexagon/), and the creator's `audit` command runs it over any skill (as
core/hexagon/). syntax.py reads the package, rules.py holds the per-module rules, checks.py the whole-package
checks.
"""
