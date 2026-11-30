import enum
import os
from dataclasses import dataclass
import sys

def prRed(s): 
    print("\033[91m{}\033[00m".format(s))

def prYellow(s): 
    print("\033[93m{}\033[00m".format(s))

class Type(enum.Enum):
    YAML = 'yaml'
    JSON = 'json'

@dataclass
class ConfigProject:

    root: str
    
    id: str = ''
    name: str = ''
    technical_name: str = ''
    title: str = ''
    category: str = 'IOT Devices'
    context: str = ''

    has_timers: bool = False
    has_stores: bool = False
    has_translations: bool = False
    
    source_path: str = ''
    _json_file: str = ''
    _yaml_file: str = ''
    html_file: str = ''
    python_file: str = ''
    node_file: str = ''
    test_file: str = ''

    _config_file: str = ''
    config_type: Type = Type.YAML

    @property
    def path_exists(self) -> bool:
        if self.source_path and not os.path.exists(self.source_path):
            os.makedirs(self.source_path, exist_ok=True)
        
        return os.path.exists(self.source_path)

    @property
    def config_exists(self) -> bool:
        if not self.path_exists or (not self._json_file and not self._yaml_file):
            return False

        return os.path.exists(self.config_file_path)

    @property
    def config_file_path(self) -> str:
        if self._config_file:
            return os.path.join(self.source_path, self._config_file)

        if self.config_type == Type.YAML:
            return os.path.join(self.source_path, self._yaml_file)
        if self.config_type == Type.JSON:
            return os.path.join(self.source_path, self._json_file)
        
        return ''

    @property
    def config_file_name(self) -> str:
        if self.config_type == Type.YAML:
            return self._yaml_file
        
        if self.config_type == Type.JSON:
            return self._json_file
        
        return self._config_file


    def __post_init__(self):
        if self.root is None:
            sys.exit(prRed('Root directory could not be retrieved.'))
        
        paths = self.root.split(os.sep)
        if not paths[len(paths)-1].startswith('hsl3-'):
            sys.exit(prRed('Root directory \'' + self.root + '\' is not valid. It should start with \'hsl3-\' followed by the project name.'))
        if not os.path.exists(self.root):
            sys.exit(prRed('Root directory \'' + self.root + '\' could not be validated.'))

        self.source_path = os.path.join(self.root, 'src', paths[len(paths)-1].replace('-', '_'))

        if not self.path_exists:
            sys.exit(prRed('Source path \'' + self.source_path + '\' does not exist and could not be created.'))

        self.name = paths[len(paths)-1][5:].replace('-', '_').title()
        self.technical_name = paths[len(paths)-1][5:].replace('-','_').lower()

        self.source_path = os.path.join(self.root, 'src', 'hsl3_'+ self.technical_name)
        self._json_file = f"config_{self.technical_name}.json"
        self._yaml_file = f"config_{self.technical_name}.yaml"
        self.context = self.technical_name

        return self.path_exists

    def set_config(self):
        json_exists = os.path.exists(os.path.join(self.source_path, self._json_file))
        yaml_exists = os.path.exists(os.path.join(self.source_path, self._yaml_file))

        self.config_type = Type.YAML if yaml_exists else Type.JSON

        if json_exists and yaml_exists:
            prYellow('Both JSON and YAML configuration files exist.')
            prYellow('Using YAML configuration file by default.')
            prYellow('Remove one of the configuration files to avoid ambiguity.')
        
        if not os.path.exists(os.path.join(self.root, "tests")):
            os.makedirs(os.path.join(self.root, "tests"))

    def finalize_setup(self, id: str, category: str, context: str, has_stores: bool, has_timers: bool, has_translations: bool):
        self.id = id
        self.category = category
        self.context = context
        self.title = str(self.id) + ' - ' + self.name.replace('_', ' ').title()
        self.has_stores = has_stores
        self.has_timers = has_timers
        self.has_translations = has_translations

        self.html_file = f"log{str(self.id)}.html"
        self.python_file = f"hsl3_{self.id}_{self.technical_name}.py"
        self.node_file = f"{self.id}_{self.technical_name}.hsl"
        self.test_file = f"test_{self.id}_{self.technical_name}.py"

        
