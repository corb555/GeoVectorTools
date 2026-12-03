"""Cerberus schema for OSM extraction configuration only.

The named CSV merge rules belong in a separate *_enrichment.yml file and
are validated by EnrichFeatures. They are not part of FEATURES_CONFIG_SCHEMA.
"""

FEATURE_DEFINITION_SCHEMA = {
    'type': 'dict', 'schema': {
        # Extraction representation used by GeoVectorTools.
        'mode': {
            'type': 'string', 'required': True, 'allowed': ['value', 'asis', 'presence', 'score'],
        },
    }
}


FEATURES_CONFIG_SCHEMA = {
    'config_type': {'type': 'string', 'required': True, 'allowed': ["Features"]},

    # OSM extraction/classification rules that determine which source records and
    # base columns become part of the category feature table.
    'osm_filter': {'type': 'dict', 'required': True},
    'extract_osm': {'type': 'dict', 'required': False},

    'id_column': {'type': 'string', 'required': True},

    'require_name': {
        'type': 'boolean', 'required': False, 'default': True
    },

    'debug_ids': {
        'type': 'list', 'schema': {'type': 'integer'}, 'required': False,
    },

    # Canonical feature-table columns. Feature construction owns this list;
    # coefficients and other scoring policy belong in MODEL_CONFIG_SCHEMA.
    'features': {
        'type': 'list', 'required': True, 'schema': {
            'type': 'dict', 'keysrules': {'type': 'string'},
            'valuesrules': FEATURE_DEFINITION_SCHEMA,
        }
    },

    'style': {'type': 'string', 'required': False},
}


# TODO remove old name
CLASSIFICATION_SCHEMA = FEATURES_CONFIG_SCHEMA
