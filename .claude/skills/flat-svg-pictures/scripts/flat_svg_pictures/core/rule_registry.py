"""The fixed lint rule vocabulary. Packs select rules; they never supply executable logic."""

RULE_IDS = frozenset(('xml', 'root', 'flat', 'stroke', 'colour', 'opacity', 'radius', 'text', 'steps',
                      'reduced-motion', 'rate', 'linear', 'budget', 'keyframes', 'transform', 'states',
                      'style', 'features', 'roles', 'accents', 'inks', 'text-size',
                      'weights', 'ink-order', 'ink-dashes', 'draw-ids', 'camera',
                      'iso-axes', 'iso-tones', 'iso-order', 'iso-alpha',
                      'registration', 'plates-per-area', 'knockout', 'readtime', 'pictogram-count'))

# Element families that can be admitted without switching off the entire flat rule.
ELEMENT_FAMILIES = {
    'linearGradient': 'gradients', 'radialGradient': 'gradients',
    'filter': 'filters', 'feGaussianBlur': 'filters', 'feDropShadow': 'filters',
    'mask': 'masks', 'pattern': 'patterns', 'clipPath': 'clip-paths',
}
ATTRIBUTE_FAMILIES = {'filter': 'filters', 'mask': 'masks'}
FEATURES = ('stroke-dasharray', 'mix-blend-mode', 'pathLength')
ALLOW = frozenset(('stroke', 'translucency') + FEATURES + tuple(ELEMENT_FAMILIES.values()))
