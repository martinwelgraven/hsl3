from datetime import date
from typing import Optional
from enum import Enum

import yaml

from hsl3.hsl3_generator.configs.dcls_module import ConfigModule
from hsl3.hsl3_generator.configs.dcls_output import ConfigOutput
from hsl3.hsl3_generator.configs.dcls_input import ConfigInput
from hsl3.hsl3_generator.configs.dcls_project import ConfigProject
from hsl3.hsl3_generator.configs.dcls_store import ConfigStore
from hsl3.hsl3_generator.configs.dcls_timer import ConfigTimer
from hsl3.hsl3_generator.configs.dcls_script import ConfigScript
from hsl3.hsl3_generator.configs.dcls_translation import ConfigTranslation, ConfigTranslationInput, ConfigTranslationOutput


class FoldedScalar(str):
    """Marker class for strings that should be rendered as folded scalars (|-) in YAML."""
    pass


def _replace_text_line_breaks(value: str) -> str:
   return value.replace('\r\n', '\n').replace('\r', '\n').replace('\n', '<br>')
   

def _to_yaml_value(value, memo=None):
    """Convert complex objects to YAML-serializable primitives recursively.
    
    Handles: dicts, lists, tuples, Enum values, dataclass instances, and primitives.
    Uses memo dict to track already-converted objects and prevent infinite loops.
    """
    if memo is None:
        memo = {}

    # Handle Enum values first - convert to their name string
    if isinstance(value, Enum):
        return value.name
    
    # Handle primitives that are YAML-safe
    if isinstance(value, (str, int, float, bool, type(None))):
        return value
    
    # Handle bytes - decode to string
    if isinstance(value, bytes):
        return value.decode('utf-8', errors='replace')
    
    # Handle date objects - convert to ISO format string
    if isinstance(value, date):
        return value.isoformat()
    
    # Handle dictionaries
    if isinstance(value, dict):
        if id(value) in memo:
            return memo[id(value)]
        result = {}
        memo[id(value)] = result
        result.update((key, _to_yaml_value(item, memo)) for key, item in value.items())
        return result
    
    # Handle lists and tuples
    if isinstance(value, (list, tuple)):
        if id(value) in memo:
            return memo[id(value)]
        result = []
        memo[id(value)] = result
        result.extend(_to_yaml_value(item, memo) for item in value)
        return result
    
    # Handle objects with __dict__ (dataclasses, custom objects)
    if hasattr(value, '__dict__'):
        if id(value) in memo:
            return memo[id(value)]
        result = {}
        memo[id(value)] = result
        result.update((key, _to_yaml_value(item, memo)) for key, item in vars(value).items())
        return result
    
    # Fallback for any other type
    return value


class YAMLfileParser:
    """Class for parsing the YAML configuration file for a logic module."""

    def read_note(self, config: ConfigProject) -> str:
        path = config.config_file_path
        with open(path, 'r', encoding='utf-8') as f:
            root = yaml.safe_load(f)
        if not isinstance(root, dict) or not isinstance(root.get('module'), dict):
            raise ValueError("Invalid YAML format: 'module' must be a mapping.")
        note = root['module'].get('note', '')
        if not isinstance(note, str):
            raise ValueError("Invalid YAML format: 'module.note' must be a string.")
        return note


    def write_yaml(self, file_name: str, node_config: ConfigModule):
        description = node_config.description
        node_config.description = _replace_text_line_breaks(description)

        warning = node_config.warning
        node_config.warning = _replace_text_line_breaks(warning)

        note = node_config.note
        node_config.note = _replace_text_line_breaks(note)

        node_dict = {'module': _to_yaml_value(node_config)}
        
        # Mark multi-line text fields for folded scalar representation (|-)
        # Check for <br> tags since _replace_text_line_breaks converts \n to <br>
        module = node_dict['module']
        for field in ['description', 'note', 'warning']:
            if isinstance(module, dict):
                if isinstance(module.get(field), str):
                    # Convert <br> back to newlines for the folded scalar
                    text_with_newlines = module[field].replace('<br>', '\n')
                    module[field] = FoldedScalar(text_with_newlines)
        
        # Create a custom SafeDumper with FoldedScalar representer
        class CustomSafeDumper(yaml.SafeDumper):
            pass
        
        def represent_folded_scalar(dumper, data):
            # Use '|' for literal block scalar (preserves newlines and trailing newlines)
            # YAML will automatically use '|-' when there's no trailing newline
            return dumper.represent_scalar('tag:yaml.org,2002:str', data, style='|')
        
        CustomSafeDumper.add_representer(FoldedScalar, represent_folded_scalar)
        
        with open(file_name, 'w', encoding='utf-8') as f:
            yaml.dump(
                node_dict,
                f,
                Dumper=CustomSafeDumper,
                default_style=None,  # Use plain scalars when possible (no quotes)
                sort_keys=False,
                allow_unicode=True,
                default_flow_style=False,
                width=float('inf'),  # Disable line wrapping - keep lines as long as needed
                encoding='utf-8'
            )

    def open_yaml(self, file_name: str) -> dict:
        with open(file_name, 'r', encoding='utf-8', newline='') as f:
            content = f.read()

        expected: dict = yaml.safe_load(content)
        if not isinstance(expected, dict):
            raise ValueError("Invalid YAML format: expected a mapping at the root.")
        if 'module' not in expected:
            raise ValueError("Invalid YAML format: 'module' key is required.")
        return expected


    def update_version(self, file_name: str, version: str, version_date: str, note: Optional[str]):
        
        node_config = self.open_yaml(file_name)
        node_config['module']['version'] = version
        node_config['module']['version_date'] = date.fromisoformat(version_date)
        if note is not None:
            node_config['module']['note'] = note

        self.write_yaml(file_name, ConfigModule(**node_config['module']))