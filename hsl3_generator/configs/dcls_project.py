import enum
import os
from dataclasses import dataclass
import sys

def prRed(s): 
    print("\033[91m{}\033[00m".format(s))

def prYellow(s): 
    print("\033[93m{}\033[00m".format(s))

class State(enum.Enum):
    NEW = 'new'
    INITIALIZING = 'initializing'
    INITIALIZED = 'initialized'
    LOAD = 'load'
    ERROR = 'error'

class Type(enum.Enum):
    YAML = 'yaml'
    JSON = 'json'

 
@dataclass
class ConfigProject:

    root: str
    state: State = State.NEW
    
    id: str = ''
    name: str = ''
    technical_name: str = ''
    title: str = ''
    category: str = 'IOT Device Data'
    context: str = ''

    has_timers: bool = False
    has_stores: bool = False
    has_translations: bool = False
    
    source_path: str = ''
    json_file: str = ''
    yaml_file: str = ''
    html_file: str = ''
    python_file: str = ''
    node_file: str = ''
    test_file: str = ''
    
    config_type: Type = Type.YAML

    def _is_valid(self, create: bool = False) -> bool:
        if create:
            if not os.path.exists(self.source_path):
                sys.exit(prRed('Source path \'' + self.source_path + '\' does not exist.'))

            return self.config_type in [Type.JSON, Type.YAML]

        else:
            json_exists = os.path.exists(os.path.join(self.source_path, self.json_file))
            yaml_exists = os.path.exists(os.path.join(self.source_path, self.yaml_file))

            return json_exists if self.config_type == Type.JSON else yaml_exists if self.config_type == Type.YAML else False

    def config_file(self, create: bool = False) -> str:
        if self._is_valid(create):
            return os.path.join(self.source_path, self.json_file) if self.config_type == Type.JSON else os.path.join(self.source_path, self.yaml_file) if self.config_type == Type.YAML else ''
        else:
            sys.exit(prRed('Configuration file for ' + self.technical_name + ' is not valid.'))


    def __post_init__(self):
        self.state = State.INITIALIZING 
                
        self._check_root() # always returns True or exits
        self._configuration_paths()        
        self.state = self._check_paths()
        self._set_base()
        
    
    def _check_root(self):
        if self.root is None:
            exit(prRed('Root directory could not be retrieved.'))
        
        paths = self.root.split(os.sep)
        if not paths[len(paths)-1].startswith('hsl3-'):
            exit(prRed('Root directory \'' + self.root + '\' is not valid. It should start with \'hsl3-\' followed by the project name.'))
        if not os.path.exists(self.root):
            exit(prRed('Root directory \'' + self.root + '\' could not be validated.'))

        return True


    def _configuration_paths(self):
        paths = self.root.split(os.sep)
        
        self.name = paths[len(paths)-1][5:]
        self.technical_name = paths[len(paths)-1][5:].replace('-','_').lower()

        self.source_path = os.path.join(self.root, 'src', 'hsl3_'+ self.technical_name)
        self.json_file = f"config_{self.technical_name}.json"
        self.yaml_file = f"config_{self.technical_name}.yaml"

    
    def _check_paths(self) -> State:
        if not os.path.exists(self.source_path):
            sys.exit(prRed("Source path does not exist: " + self.source_path))
            return State.ERROR
        
        json_exists = os.path.exists(os.path.join(self.source_path, self.json_file))
        yaml_exists = os.path.exists(os.path.join(self.source_path, self.yaml_file))

        if not json_exists and not yaml_exists:
            return State.NEW
        if json_exists and yaml_exists:
            prYellow("Both JSON and YAML configuration files exist. Using YAML by default.")
            prYellow("To use YAML, please remove the JSON configuration file.")
            prYellow("Removing one file is recommended for consistency purposes.")
        
        return State.LOAD

    def _set_base(self):
        self.context = f"{self.technical_name}"
        
    def finalize_setup(self, id: str, category: str, context: str):
        self.id = id
        self.category = category
        self.context = context
        self.title = self.id + ' - ' + self.name.replace('-', ' ').title()
        

        self.html_file = f"log{str(self.id)}.html"
        self.python_file = f"hsl3_{self.id}_{self.technical_name}.py"
        self.node_file = f"{self.id}_{self.technical_name}.hsl"
        self.test_file = f"test_{self.id}_{self.technical_name}.py"

        if not os.path.exists(os.path.join(self.root, "tests")):
            os.makedirs(os.path.join(self.root, "tests"))
