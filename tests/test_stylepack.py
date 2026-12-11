"""The pack schema is strict, pure and independent of file access."""
import json
from dataclasses import FrozenInstanceError

import pytest

from conftest import SKILL
from flat_svg_pictures.core import stylepack
from flat_svg_pictures.core.errors import Refused
from flat_svg_pictures.core.rule_registry import RULE_IDS

BASE = dict(slug='sample', title='Sample', family='ink', summary='A sample profile.')


def pack(**changes):
    return stylepack.parse(json.dumps(dict(BASE, **changes)))


def test_defaults_and_frozen_collections():
    parsed = pack(roles={'ink': ['sign-ink']}, rules={'radius': False})
    assert parsed.allow == frozenset() and parsed.weights == ()
    assert parsed.limits.max_motion_hz == 3 and parsed.max_accents is None
    assert parsed.limits.max_inks is None and parsed.enabled('colour')
    assert not parsed.enabled('radius') and parsed.roles['ink'] == ('sign-ink',)
    with pytest.raises(FrozenInstanceError):
        parsed.slug = 'changed'
    with pytest.raises(TypeError):
        parsed.roles['ink'] = ('changed',)
    with pytest.raises(TypeError):
        parsed.rules['colour'] = False
    with pytest.raises(FrozenInstanceError):
        parsed.limits.max_inks = 4


@pytest.mark.parametrize('family', stylepack.FAMILIES)
def test_every_family_can_be_expressed(family):
    assert pack(family=family).family == family


def test_all_documented_capabilities_parse():
    parsed = pack(roles={'ground': ['floor'], 'ink': ['sign-ink'], 'accent': ['teal']}, max_accents=1,
                  allow=sorted(stylepack.ALLOW), weights=[1, 2.5],
                  limits={'max_inks': 3, 'min_text_px': 12, 'max_text_px': 24, 'max_motion_hz': 2,
                          'max_stops': 8, 'max_keyframes': 4}, rules={rule: False for rule in RULE_IDS},
                  pitfalls=[{'id': 'stroke', 'symptom': 'Heavy line.', 'cause': 'Wrong width.', 'fix': 'Use 1 px.'}])
    assert parsed.weights == (1, 2.5) and parsed.limits.max_stops == 8
    assert parsed.roles['accent'] == ('teal',) and parsed.max_accents == 1
    assert parsed.pitfalls[0].fix == 'Use 1 px.'
    assert all(not parsed.enabled(rule) for rule in RULE_IDS)


@pytest.mark.parametrize('change,key', [
    ({'extra': True}, 'extra'), ({'slug': '../flat'}, 'slug'), ({'slug': 'two--words'}, 'slug'),
    ({'title': None}, 'title'), ({'family': 'unknown'}, 'family'), ({'family': []}, 'family'),
    ({'summary': 'Two. Sentences.'}, 'summary'), ({'summary': 'Two\nlines'}, 'summary'),
    ({'roles': []}, 'roles'), ({'roles': {'ink': 'white'}}, 'roles.ink'),
    ({'roles': {'ink': []}}, 'roles.ink'), ({'roles': {'ink': [1]}}, 'roles.ink'),
    ({'roles': {'ink': ['--white']}}, 'roles.ink'), ({'roles': {'bad name': ['white']}}, 'roles.'),
    ({'roles': {'ink': ['white', 'white']}}, 'roles.ink'),
    ({'max_accents': True}, 'max_accents'), ({'max_accents': -1}, 'max_accents'),
    ({'max_accents': 1.5}, 'max_accents'), ({'allow': 'stroke'}, 'allow'),
    ({'allow': ['unknown']}, 'allow'), ({'allow': ['stroke', 'stroke']}, 'allow'),
    ({'weights': {}}, 'weights'), ({'weights': [True]}, 'weights'), ({'weights': [0]}, 'weights'),
    ({'weights': [-1]}, 'weights'), ({'weights': ['2']}, 'weights'), ({'weights': [1, 1]}, 'weights'),
    ({'weights': [float('nan')]}, 'weights'), ({'weights': [float('inf')]}, 'weights'),
    ({'limits': []}, 'limits'), ({'limits': {'typo': 1}}, 'limits.typo'),
    ({'limits': {'max_inks': False}}, 'limits.max_inks'),
    ({'limits': {'max_inks': 2.0}}, 'limits.max_inks'),
    ({'limits': {'max_motion_hz': 0}}, 'limits.max_motion_hz'),
    ({'limits': {'max_motion_hz': None}}, 'limits.max_motion_hz'),
    ({'limits': {'max_motion_hz': float('nan')}}, 'limits.max_motion_hz'),
    ({'limits': {'min_text_px': 0}}, 'limits.min_text_px'),
    ({'limits': {'min_text_px': 24, 'max_text_px': 12}}, 'limits.min_text_px'),
    ({'limits': {'max_stops': None}}, 'limits.max_stops'),
    ({'limits': {'max_keyframes': -1}}, 'limits.max_keyframes'),
    ({'rules': []}, 'rules'), ({'rules': {'typo': True}}, 'rules.typo'),
    ({'rules': {'radius': 1}}, 'rules.radius'), ({'rules': {'flat': 'false'}}, 'rules.flat'),
    ({'pitfalls': {}}, 'pitfalls'), ({'pitfalls': [None]}, 'pitfalls[0]'),
    ({'pitfalls': [{'id': 'stroke'}]}, 'pitfalls[0].symptom'),
    ({'pitfalls': [{'id': 'stroke', 'symptom': 's', 'cause': 'c', 'fix': '', 'extra': 1}]}, 'extra'),
    ({'pitfalls': [{'id': 'stroke', 'symptom': 's', 'cause': 'c', 'fix': False}]}, 'pitfalls[0].fix'),
    ({'pitfalls': [{'id': 'typo', 'symptom': 's', 'cause': 'c', 'fix': 'f'}]}, 'pitfalls[0].id'),
])
def test_invalid_values_name_the_key(change, key):
    with pytest.raises(Refused) as refused:
        pack(**change)
    assert key in str(refused.value)


@pytest.mark.parametrize('text,key', [
    ('{', 'pack'), ('[]', 'pack'), ('null', 'pack'), ('{}', 'slug'),
    ('{"slug":"one","slug":"two"}', 'slug'),
    ('{"limits":{"max_inks":1,"max_inks":2}}', 'max_inks'),
])
def test_invalid_json_and_duplicate_keys(text, key):
    with pytest.raises(Refused, match=key):
        stylepack.parse(text)


def test_flat_pack_explicitly_encodes_the_legacy_defaults():
    parsed = stylepack.parse((SKILL / 'styles/flat/pack.json').read_text())
    assert parsed.slug == parsed.family == 'flat'
    assert parsed.limits == stylepack.FLAT.limits
    assert not parsed.roles and not parsed.allow and not parsed.weights
    assert parsed.max_accents is None
    legacy = {rule for rule in RULE_IDS if not rule.startswith('iso-')} - {
        'weights', 'ink-order', 'ink-dashes', 'draw-ids', 'pictogram-count'}
    assert set(parsed.rules) == legacy and all(parsed.rules.values())
    assert {pitfall.id for pitfall in parsed.pitfalls} == legacy


def test_look_limits_have_finite_ranges_and_ordered_coverage():
    parsed = pack(limits={'min_delta_e': 12, 'min_subject_share': .05, 'max_subject_share': .8,
                          'min_edge_margin': .04})
    assert parsed.limits.min_delta_e == 12 and parsed.limits.min_subject_share == .05
    for limits, key in [({'min_delta_e': True}, 'min_delta_e'),
                        ({'min_delta_e': float('nan')}, 'min_delta_e'),
                        ({'min_subject_share': -1}, 'min_subject_share'),
                        ({'max_subject_share': 1.1}, 'max_subject_share'),
                        ({'min_edge_margin': .6}, 'min_edge_margin'),
                        ({'min_subject_share': .9, 'max_subject_share': .5}, 'min_subject_share')]:
        with pytest.raises(Refused, match=key):
            pack(limits=limits)
