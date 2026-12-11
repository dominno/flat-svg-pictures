"""Optional real-browser proof: multiply must survive the SVG-as-image boundary, with captured pixels."""
import struct
import zlib

import pytest

from conftest import ROOT
from flat_svg_pictures.adapters.browser import BrowserAdapter
from flat_svg_pictures.core import colors, lint, svg
from flat_svg_pictures.core.capture import Shot
from flat_svg_pictures.app import stylepacks
from flat_svg_pictures.port.browser import BrowserUnavailable


def pixel_rows(png):
    """Decode the RGB(A), non-interlaced PNG screenshots emitted by Chromium, using only the stdlib."""
    assert png[:8] == b'\x89PNG\r\n\x1a\n'
    offset, compressed = 8, bytearray()
    while offset < len(png):
        size = int.from_bytes(png[offset:offset+4], 'big')
        name, body = png[offset+4:offset+8], png[offset+8:offset+8+size]
        if name == b'IHDR':
            width, height, depth, colour, _, _, interlaced = struct.unpack('>IIBBBBB', body)
            assert depth == 8 and colour in (2, 6) and interlaced == 0
        if name == b'IDAT':
            compressed.extend(body)
        offset += size + 12
    channels = 3 if colour == 2 else 4
    stride = width * channels
    data, rows, previous = zlib.decompress(compressed), [], bytearray(stride)
    for y in range(height):
        start = y * (stride+1)
        method, row = data[start], bytearray(data[start+1:start+1+stride])
        for x in range(stride):
            a = row[x-channels] if x >= channels else 0
            b, c = previous[x], previous[x-channels] if x >= channels else 0
            if method == 4:
                prediction = a + b - c
                choices = (a, b, c)
                predictor = min(choices, key=lambda value: abs(prediction-value))
            else:
                predictor = (0, a, b, (a+b)//2)[method]
            row[x] = (row[x]+predictor) & 255
        rows.append([tuple(row[x:x+3]) for x in range(0, stride, channels)])
        previous = row
    return rows


def test_multiply_renders_inside_an_img_and_capture_has_darker_overlap(tmp_path):
    pytest.importorskip('playwright.sync_api')
    browser = BrowserAdapter()
    if browser.missing():
        pytest.skip('not run: ' + browser.missing())
    source = ROOT / 'tests/fixtures/print-img/index.html'
    out = tmp_path / 'print-img.png'
    try:
        browser.capture(Shot(str(source), str(out), 240, 320, 1, 0, False))
    except BrowserUnavailable as problem:
        pytest.skip(str(problem))
    rows = pixel_rows(out.read_bytes())
    for x, y, expected in [(5, 5, (255, 255, 255)), (30, 60, (255, 128, 128)),
                           (180, 60, (128, 128, 255)), (120, 60, (128, 64, 128))]:
        for row in (y, y + 160):
            assert all(abs(a-b) <= 1 for a, b in zip(rows[row][x], expected)), (x, row, rows[row][x], expected)


def test_probe_sources_and_fallback_token_match_the_core_contract():
    folder = ROOT / 'tests/fixtures/print-img'
    tokens = colors.parse_tokens((folder / 'tokens.css').read_text(), 'css')
    assert tokens['overprint-rose-blue'] == colors.overprint_token(tokens['rose'], tokens['blue']) == '#804080'
    assert lint.check_files({'plates.svg': (folder / 'plates.svg').read_text()}, tokens,
                            stylepacks.load('_test-print')) == []
    fallback = (folder / 'fallback.svg').read_text()
    assert lint.check_files({'fallback.svg': fallback}, tokens) == []
    root = svg.parse(fallback)
    overlap = next(e for e in svg.walk(root) if 'data-overprint' in e.attrs)
    assert overlap.attrs['fill'] == tokens['overprint-rose-blue']
    assert 'mix-blend-mode' not in fallback


@pytest.mark.parametrize('first,second,expected', [('#ff8080', '#8080ff', '#804080'),
                                                 ('#fff', 'rgb(12, 34, 56)', '#0c2238'),
                                                 ('#000', '#abcdef', '#000000')])
def test_fallback_token_multiplication(first, second, expected):
    assert colors.overprint_token(first, second) == expected


@pytest.mark.parametrize('value', ['#ffffff80', 'none', 'red', 'var(--ink)'])
def test_fallback_refuses_nonopaque_or_unresolved_colours(value):
    from flat_svg_pictures.core.errors import Refused
    with pytest.raises(Refused, match='opaque RGB'):
        colors.overprint_token(value, '#ffffff')
