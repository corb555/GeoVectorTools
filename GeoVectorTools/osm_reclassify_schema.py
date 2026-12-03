"""Dependency-light schema for ordered OSM vector reclassification."""
from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

TAG_KEY = re.compile(r'^[^\s=!,/*]+$')
LAYER_NAME = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
OUTPUT_VALUE_MAX = 255

@dataclass(frozen=True, slots=True)
class TagTest:
    """A literal OSM tag test; absent keys never match, including inequality."""
    key: str
    values: tuple[str, ...] = ()
    negate: bool = False

    @classmethod
    def parse(cls, expression: str) -> TagTest:
        """Parse key, key=value1,value2, or key!=value1,value2."""
        if not isinstance(expression, str):
            raise ValueError(f'Expected a string tag expression: {expression!r}')
        key, op, raw = expression.partition('!=') if '!=' in expression else expression.partition('=')
        values = tuple(raw.split(',')) if op else ()
        if not TAG_KEY.fullmatch(key) or any(not v or v != v.strip() or '*' in v or '=' in v for v in values):
            raise ValueError(f'Invalid literal tag expression: {expression!r}')
        return cls(key, values, op == '!=')

    def matches(self, tags: Mapping[str, str]) -> bool:
        """Return whether the key is present and its value satisfies the test."""
        if self.key not in tags:
            return False
        if not self.values:
            return True
        matched = tags[self.key] in self.values
        return not matched if self.negate else matched

_TEST_LIST = {'type': 'list', 'schema': {'type': 'string', 'empty': False}}
OSM_CLASS_SCHEMA = {
    'name': {'type': 'string', 'required': True, 'empty': False},
    'value': {'type': 'integer', 'required': True, 'min': 1, 'max': OUTPUT_VALUE_MAX},
    'include': {**_TEST_LIST, 'required': True, 'minlength': 1},
    'require': _TEST_LIST,
    'exclude': _TEST_LIST,
    'min_area_m2': {'type': 'number', 'min': 0},
    'area_exempt_tags': _TEST_LIST,
}
OSM_RECLASSIFY_SCHEMA = {
    'config_type': {'type': 'string', 'required': True, 'allowed': ['OSMReclassify']},
    'classes': {'type': 'list', 'required': True, 'minlength': 1,
                'schema': {'type': 'dict', 'schema': OSM_CLASS_SCHEMA}},
}

def validate_osm_reclassify_semantics(config: Mapping[str, Any]) -> None:
    """Check class uniqueness, literal tag syntax and finite area thresholds."""
    names, values = set(), set()
    for entry in config['classes']:
        name, value = entry['name'], entry['value']
        if not LAYER_NAME.fullmatch(name) or name.lower().startswith(('gpkg_', 'sqlite_', 'rtree_')):
            raise ValueError(f'Invalid output layer name: {name!r}')
        if name.lower() in names or value in values or isinstance(value, bool):
            raise ValueError(f'Duplicate class name/value or invalid value: {name}, {value}')
        names.add(name.lower())
        values.add(value)
        for field in ('include', 'require', 'exclude', 'area_exempt_tags'):
            for expression in entry.get(field, ()):
                TagTest.parse(expression)
        area = entry.get('min_area_m2', 0)
        if isinstance(area, bool) or not math.isfinite(area) or area < 0:
            raise ValueError(f'{name}: invalid min_area_m2')


def validate_osm_reclassify_config(config: Mapping[str, Any]) -> dict[str, Any]:
    """Return a structurally and semantically validated configuration."""
    from cerberus import Validator
    if not isinstance(config, Mapping):
        raise ValueError('Expected an OSMReclassify mapping')
    validator = Validator(OSM_RECLASSIFY_SCHEMA, allow_unknown=False)
    if not validator.validate(dict(config)):
        raise ValueError(f'Invalid OSMReclassify configuration: {validator.errors}')
    validate_osm_reclassify_semantics(validator.document)
    return validator.document
