import os
import json
from dataclasses import asdict
from datetime import date
from typing import Optional
from enum import Enum

from hsl3.hsl3_generator.configs.dcls_module import ConfigModule
from hsl3.hsl3_generator.configs.dcls_project import ConfigProject


def _to_json_value(value):
    """Convert complex objects to JSON-serializable primitives.
    
    Handles: Enums (convert to name), dates (to ISO format), and nested structures.
    """
    if isinstance(value, Enum):
        return value.name
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, bytes):
        return value.decode('utf-8', errors='replace')
    if isinstance(value, dict):
        return {key: _to_json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_json_value(item) for item in value]
    return value


class JSONfileParser:
    """ Class for parsing the JSON configuration file for a logic module. """

    def read_note(self, config: ConfigProject) -> str:
        path = os.path.join(config.source_path, config._json_file)
        with open(path, 'r', encoding='utf-8') as f:
            root = json.loads(f.read())
        if not isinstance(root, dict) or not isinstance(root.get('module'), dict):
            raise ValueError("Invalid JSON format: 'module' must be a mapping.")
        note = root['module'].get('note', '')
        if not isinstance(note, str):
            raise ValueError("Invalid JSON format: 'module.note' must be a string.")
        return note
    

    def unparse_json(self, node_config: ConfigModule) -> dict:
        def without_private_elements(value):
            if isinstance(value, dict):
                return {
                    key: without_private_elements(item)
                    for key, item in value.items()
                    if not key.startswith('_')
                }
            if isinstance(value, list):
                return [without_private_elements(item) for item in value]
            return value

        module = without_private_elements(asdict(node_config))
        # Convert Enums, dates, and bytes to JSON-serializable values
        module = _to_json_value(module)
        return {'module': module}

    def write_json(self, file_name: str, node_config: ConfigModule):
        with open(file_name, 'w', encoding='utf-8') as f:
            json.dump(self.unparse_json(node_config), f, default=str, indent=4, ensure_ascii=False)

    def open_json(self, file_name: str) -> dict:
        with open(file_name, 'r', encoding='utf-8', newline='') as f:
            content = f.read()

        expected: dict = json.loads(content)
        if not isinstance(expected, dict):
            raise ValueError("Invalid JSON format: expected a mapping at the root.")
        elif 'module' not in expected.keys():
            raise ValueError("Invalid JSON format: expected at least one key.")
        else:
            return expected

    def update_version(self, file_name: str, version: str, version_date: str, note: Optional[str]):
            
        node_config = self.open_json(file_name)
        node_config['module']['version'] = version
        node_config['module']['version_date'] = date.fromisoformat(version_date)
        if note is not None:
            node_config['module']['note'] = note

        self.write_json(file_name, ConfigModule(**node_config['module']))
