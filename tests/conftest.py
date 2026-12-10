"""Test setup: import the helper package from the skill's scripts/ folder and wire its ports, as the launcher does."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / '.claude' / 'skills' / 'flat-svg-pictures'
SCRIPTS = SKILL / 'scripts'
PACKAGE = 'flat_svg_pictures'

sys.dont_write_bytecode = True  # keep __pycache__ out of the skill folder
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import flat_svg_pictures.cli  # noqa: E402,F401  (importing the CLI binds every port to its adapter)
