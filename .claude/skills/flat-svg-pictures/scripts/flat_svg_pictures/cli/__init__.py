"""CLI: the driving adapter. Importing it binds every port to its adapter (wiring.py) once."""
from .wiring import wire

wire()

from .main import main  # noqa: E402

__all__ = ['main']
