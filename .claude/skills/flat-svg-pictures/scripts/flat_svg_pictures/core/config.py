"""Settings of the flat-svg-pictures helper. Plain values only: the rest of the code reads them, nothing writes them."""
from typing import Dict, Tuple

NAME = 'flat-svg-pictures'
COMMAND = 'flat-svg-pictures'
# The oldest Python the helper supports; doctor fails below it.
MIN_PYTHON = (3, 9)
# Programs the skill cannot work without (doctor fails when one is missing) and programs that only enable extras
# (doctor warns). Example: REQUIRED_TOOLS = ('git',)
REQUIRED_TOOLS = ()
OPTIONAL_TOOLS = ()
# The oldest version of such a program the skill works with; doctor treats an older one as missing. Example:
# MIN_TOOL_VERSIONS = {'git': (2, 26)}
MIN_TOOL_VERSIONS: Dict[str, Tuple[int, ...]] = {}
