"""Count significant OSM tag keys using explicit exclusion and grouping rules."""

from pathlib import Path
import yaml


class SignificantTagCounter:
    """Count keys: unlisted=1, exact 0=exclude, ``prefix*`` group=once.

    ``count`` accepts string keys, mappings, or legacy OSM tag objects with ``.k``.
    Values are never inspected. Legacy optional constructor/count arguments remain
    accepted by existing GeoVectorTools call sites.
    """

    def __init__(self, yaml_path: str, debug_nodes=None, log_level=None):
        self.ignore_tags = self._load_ignore_tags(yaml_path)
        self.unmatched_tags = set()
        self.log_level = log_level
        self._groups = tuple(pattern[:-1] for pattern, rule in self.ignore_tags.items()
                             if rule == 'group')

    @staticmethod
    def _load_ignore_tags(path: str) -> dict:
        config_path = Path(path)
        try:
            with config_path.open('r', encoding='utf-8') as stream:
                rules = yaml.safe_load(stream)
        except (OSError, yaml.YAMLError) as exc:
            raise ValueError(f'Cannot load tag rules from {config_path}: {exc}') from exc
        if not isinstance(rules, dict):
            raise ValueError(f'Tag rules {config_path} must be a YAML mapping of keys to 0 or group')
        for pattern, action in rules.items():
            if not isinstance(pattern, str) or not pattern:
                raise ValueError(f'Invalid tag rule key {pattern!r} in {config_path}')
            if type(action) is int and action == 0 and '*' not in pattern:
                continue
            if action == 'group' and pattern.endswith('*') and pattern.count('*') == 1 and len(pattern) > 1:
                continue
            raise ValueError(
                f'Invalid tag rule {pattern!r}: {action!r} in {config_path}; '
                'use 0 for an exact key or group for a prefix ending in *.'
            )
        return rules

    @staticmethod
    def _key(tag):
        if isinstance(tag, str):
            return tag
        if hasattr(tag, 'k'):
            return str(tag.k)
        raise TypeError(f'Expected tag keys or OSM tag objects, received {type(tag).__name__}')

    def count(self, tags, osm_id=None, log_level=None) -> int:
        seen_groups = set()
        count = 0
        for tag in tags or ():
            key = self._key(tag)
            if self.ignore_tags.get(key) == 0:
                continue
            group = next((prefix for prefix in self._groups if key.startswith(prefix)), None)
            if group is not None:
                if group not in seen_groups:
                    seen_groups.add(group)
                    count += 1
            else:
                self.unmatched_tags.add(key)
                count += 1
        return count
