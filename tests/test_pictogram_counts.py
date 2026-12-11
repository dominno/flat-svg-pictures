"""Count mutations must fail without changing existing flat behaviour."""
from dataclasses import replace

import pytest

from conftest import ROOT, SKILL
from flat_svg_pictures.core import colors, lint, stylepack

FOLDER = SKILL / 'styles/pictogram'
PACK = stylepack.parse((FOLDER / 'pack.json').read_text())
TOKENS = colors.parse_tokens((FOLDER / 'tokens.css').read_text(), 'css')
PICTURE = (ROOT / 'examples/styles/pictogram.svg').read_text()


def count_findings(source, pack=PACK):
    findings = lint.check_files({'chart.svg': source}, TOKENS, pack)
    assert not any(f.rule == 'xml' for f in findings), findings
    return [f for f in findings if f.rule == 'pictogram-count']


def test_checked_unit_legend_category_values_and_population():
    assert count_findings(PICTURE) == []
    assert 'data-count-value="12"' in PICTURE
    assert PICTURE.count('data-count-icon="sprout"') == 10


@pytest.mark.parametrize('before,after,message', [
    ('data-count-total="20"', 'data-count-total="22"', 'adding up'),
    ('data-count-unit="2"', 'data-count-unit="3"', 'times unit'),
    ('data-count-unit="2"', 'data-count-unit="0"', 'positive integer'),
    ('data-count-unit="2"', 'data-count-unit="NaN"', 'positive integer'),
    ('data-count-value="12"', 'data-count-value="11"', 'fractional icons'),
    ('data-count-value="12"', 'data-count-value="12.0"', 'nonnegative integers'),
    ('1 icon = 2 seedlings', '1 icon = 3 seedlings', 'outside legend'),
    ('12 basil', '14 basil', 'outside caption'),
    ('20 seedlings total', '22 seedlings total', 'outside caption'),
    ('data-count-legend="nursery"', 'data-count-legend="missing"', 'outside legend'),
    ('id="basil"', 'id="chard"', 'unique ids'),
    ('data-count-value="12"', 'data-count-value="12" transform="scale(2)"', 'translation-only'),
    ('translate(290 300)', 'scale(2)', 'translation-only'),
    ('Q-24-24-23-44', 'Q-22-22-23-44', 'identical geometry'),
    ('fill="#3e795c"', 'fill="#254d3d"', 'identical geometry'),
    ('id="nursery"', 'id="nursery" display="none"', 'override paint or visibility'),
    ('<g id="basil"', '<path fill="#3e795c"/><g id="basil"', 'declared category groups'),
    ('data-count-value="12">', 'data-count-value="12"><path fill="#3e795c"/>', 'declared counted icons'),
])
def test_tally_cannot_drift_silently(before, after, message):
    assert before in PICTURE
    findings = count_findings(PICTURE.replace(before, after, 1))
    assert any(message in f.message for f in findings), findings


def test_missing_chart_and_nested_or_hidden_source_are_refused():
    assert count_findings('<svg/>')
    assert count_findings(PICTURE.replace('<g data-class="unit-chart"', '<defs><g data-class="unit-chart"').replace(
        '  <g class="captions"', '</defs>  <g class="captions"'))
    assert count_findings(PICTURE.replace('data-count-icon="sprout"', 'data-count-icon="sprout" opacity="0"', 1))


def test_rule_is_explicitly_opted_in_and_can_be_switched_off():
    bad = PICTURE.replace('data-count-total="20"', 'data-count-total="99"')
    assert count_findings(bad)
    assert count_findings(bad, replace(PACK, rules={})) == []
    assert count_findings(bad, replace(PACK, rules={'pictogram-count': False})) == []
