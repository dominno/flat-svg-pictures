"""Range planning is deterministic; the browser stays optional; strips reuse the sheet renderer."""
import json
import pytest
from flat_svg_pictures.app import capture
from flat_svg_pictures.cli.main import main
from flat_svg_pictures.core.capture import range_times, series
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.port import browser
from helpers import view
from test_browser_port import FakeBrowser


def test_decimal_grid_names_and_nondivisible_endpoints():
    assert range_times('0:0.3:0.1') == [0,.1,.2,.3]
    assert range_times('1:1:0.1') == [1]
    assert range_times('0:1:0.3') == [0,.3,.6,.9]
    shots = series('a.svg', 'frames/t.png', (40,30), 2, '0:1:.5', True)
    assert [shot.out for shot in shots] == ['frames/t-0000.png','frames/t-0001.png','frames/t-0002.png']
    assert [shot.at for shot in shots] == [0,.5,1]
    assert shots == series('a.svg', 'frames/t.png', (40,30), 2, '0:1:.5', True)
    assert all(shot.reduced_motion and shot.scale == 2 for shot in shots)


@pytest.mark.parametrize('value', ['0:1', 'a:1:1', '0:1:0', '1:0:1', '-1:1:1', '0:1:-1',
                                    'nan:1:1', '0:Infinity:1', '0:1000:1', '0:1:1e-100000',
                                    '0:1e9999:1', '0:1:True'])
def test_invalid_ranges_are_refused(value):
    with pytest.raises(Refused):
        range_times(value)


def test_range_use_case_and_cli_keep_time_order_and_validate_before_browser(tmp_path, capsys):
    source = str(tmp_path/'a.svg')
    (tmp_path/'a.svg').write_text(view('',40,30))
    fake = FakeBrowser()
    with browser.use.bound(fake):
        assert main(['capture',source,'--out',str(tmp_path/'t.png'),'--range','0:1:.5','--json']) == 0
        frames = json.loads(capsys.readouterr().out)['frames']
        assert [frame['at'] for frame in frames] == [0,.5,1]
        assert len(fake.shots) == 3 and fake.shots[-1].out.endswith('t-0002.png')
        with pytest.raises(Refused):
            capture.run_range(source,str(tmp_path/'x.jpg'),None,1,'0:1:.5',False)
        assert len(fake.shots) == 3
    with browser.use.bound(FakeBrowser(missing='missing Chromium')):
        assert main(['capture',source,'--out',str(tmp_path/'t.png'),'--range','0:1:.5','--json']) == 1
    assert json.loads(capsys.readouterr().out)['message'].startswith('not run:')


def png(width, height):
    return b'\x89PNG\r\n\x1a\n'+b'\0\0\0\rIHDR'+width.to_bytes(4,'big')+height.to_bytes(4,'big')+b'\x08\x06'+bytes(7)


def test_strip_keeps_argument_order_and_relative_escaped_paths(tmp_path, capsys):
    frames = tmp_path/'frames'
    frames.mkdir()
    for name in ('z #.png','a.png'):
        (frames/name).write_bytes(png(40,30))
    out = str(tmp_path/'strip.html')
    args = ['strip',str(frames/'z #.png'),str(frames/'a.png'),'--out',out,'--title','<Frames>','--json']
    assert main(args) == 0
    report = json.loads(capsys.readouterr().out)
    assert report['result']['pictures'] == 2
    page = (tmp_path/'strip.html').read_text()
    assert 'src="frames/z%20%23.png"' in page and '&lt;Frames&gt;' in page
    assert page.index('0000 frames/z') < page.index('0001 frames/a')
    assert 'width="80" height="60"' in page
    assert main(args) == 0 and page == (tmp_path/'strip.html').read_text()


def test_strip_rejects_bad_png_before_writing(tmp_path):
    (tmp_path/'bad.png').write_bytes(b'bad')
    assert main(['strip',str(tmp_path/'bad.png'),'--out',str(tmp_path/'strip.html')]) == 4
    assert not (tmp_path/'strip.html').exists()
