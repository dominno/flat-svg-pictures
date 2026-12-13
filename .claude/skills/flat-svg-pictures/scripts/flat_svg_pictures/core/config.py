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

# The picture rules (references/style.md, references/animation.md). Motion: no stroke shorter than MIN_STROKE
# seconds (at most 3 Hz), at most MAX_STOPS stops per @keyframes and MAX_KEYFRAMES @keyframes per file.
MIN_STROKE = 1 / 3
MAX_STOPS = 16
MAX_KEYFRAMES = 12
# Fully visible caption time: words / pack rate + pack pad, with this fixed floor.
READ_RATE = 3.0
READ_PAD = 0.6
MIN_READ_HOLD = 1.8
# A travelling token visits at most this many stations: 2 stops each plus 4 must fit in MAX_STOPS.
MAX_STATIONS = 6
# One scale per class in a view: scales may differ by this fraction at most.
SCALE_TOLERANCE = 0.02
# Flat style: no element that paints depth, texture or a raster, and no script.
NOT_FLAT = ('linearGradient', 'radialGradient', 'filter', 'mask', 'pattern', 'clipPath', 'image', 'foreignObject',
            'script', 'feGaussianBlur', 'feDropShadow')
# Classes with their own rules: signs may use strokes; shadows and veils may be translucent; zones, shadows, signs
# and captions are not bodies, so the radius rule leaves them alone; text lives only in captions.
SIGN, SHADOW, VEIL, ZONE, CAPTIONS = 'sign', 'shadow', 'veil', 'zone', 'captions'
SIGNS = ('safe', 'warning', 'prohibit', 'info', 'unknown')
# Radius by the shorter on-screen side: up to 12 px a pill (half the side), then 4, 6 and 8 px.
RADIUS_STEPS = ((28.0, 4.0), (48.0, 6.0))
PILL_UP_TO, LARGE_RADIUS, RADIUS_SLACK = 12.0, 8.0, 0.5
# The states table a new object starts with; `look` is advice for the drawing, `sign` one of SIGNS or ''.
DEFAULT_STATES = (
    ('idle', False, '', 'still, the base colours'),
    ('working', True, '', 'moves in place: eased, at most 3 Hz, the shadow stays on the floor'),
    ('blocked', False, 'prohibit', 'still, prohibit sign'),
    ('unknown', False, 'unknown', 'grey body on hatching, unknown sign'),
)
# Palette check (references/style.md, Tokens): material bases at least PALETTE_MIN Delta E (CIE76) apart, tones of
# different materials that could touch at least PALETTE_TONE_MIN (the flat pack's look contrast), every material
# base at least PALETTE_SIGN_MIN from each sign colour.
PALETTE_MIN = 20.0
PALETTE_TONE_MIN = 8.0
PALETTE_SIGN_MIN = 20.0
