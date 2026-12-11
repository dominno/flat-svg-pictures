"""Optional Chromium checks for actual camera projection and fixed-width ink in SVG image documents."""
import pytest

from flat_svg_pictures.core import timeline
from helpers import view


def scene():
    css = timeline.plan({'name': 'look', 'duration': 2, 'camera': [
        {'t': 0, 'x': 0, 'y': 0, 'zoom': 1}, {'t': 1, 'x': 0, 'y': 0, 'zoom': 2}]}).css
    ink = '<path d="M20 40H60" fill="none" stroke="#000" stroke-width="4" vector-effect="non-scaling-stroke"/>'
    screen = '<g class="look-screen"><rect x="10" y="10" width="20" height="8" fill="#d64545"/></g>'
    return view('<g class="look-camera">' + ink + '</g>' + screen, 200, 120, css), screen


def test_projection_midpoint_and_reduced_pose(chromium, tmp_path):
    source = tmp_path / 'camera.svg'
    source.write_text(scene()[0])
    page = chromium.new_page(viewport={'width': 200, 'height': 120}, reduced_motion='no-preference')
    page.goto(source.as_uri())
    page.evaluate('document.getAnimations().forEach(a => { a.pause(); a.currentTime = 500 })')
    scale = page.eval_on_selector('.look-camera', 'e => new DOMMatrix(getComputedStyle(e).transform).a')
    assert scale == pytest.approx(4 / 3, abs=1e-5)
    assert page.eval_on_selector('.look-screen', 'e => getComputedStyle(e).transform') == 'none'
    page.emulate_media(reduced_motion='reduce')
    assert page.eval_on_selector('.look-camera', 'e => new DOMMatrix(getComputedStyle(e).transform).a') == 1


def test_img_camera_matches_fixed_ink_width_reference(chromium, tmp_path):
    source, screen = scene()
    (tmp_path / 'camera.svg').write_text(source)
    reference = view('<path d="M40 80H120" fill="none" stroke="#000" stroke-width="4"/>' + screen, 200, 120)
    expected = tmp_path / 'reference.svg'
    expected.write_text(reference)
    html = tmp_path / 'index.html'
    html.write_text('<!doctype html><style>body{margin:0}</style><img src="camera.svg" width="200" height="120">')
    page = chromium.new_page(viewport={'width': 200, 'height': 120}, reduced_motion='no-preference')
    page.goto(html.as_uri())
    page.wait_for_function('document.images[0].complete && document.images[0].naturalWidth > 0')
    before = page.screenshot()
    page.wait_for_timeout(1150)
    after = page.screenshot(path=str(tmp_path / 'camera-img-final.png'))
    page.goto(expected.as_uri())
    assert after == page.screenshot(path=str(tmp_path / 'camera-reference.png'))
    assert before != after
