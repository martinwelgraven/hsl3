import os
import ast
import base64
import gzip
import sys
import yaml
import json
from datetime import date

from hsl3.hsl3_generator.configs.dcls_module import ConfigModule, get_base_node_config
from hsl3.hsl3_generator.configs.dcls_input import ConfigInput
from hsl3.hsl3_generator.configs.dcls_output import ConfigOutput
from hsl3.hsl3_generator.configs.dcls_project import ConfigProject, Type
from hsl3.hsl3_generator.configs.dcls_store import ConfigStore
from hsl3.hsl3_generator.configs.dcls_timer import ConfigTimer
from hsl3.hsl3_generator.configs.dcls_script import ConfigScript
from hsl3.hsl3_generator.configs.dcls_translation import ConfigTranslation, ConfigTranslationInput, ConfigTranslationOutput
from hsl3.hsl3_generator.configs.dcls_store import StoreType
from hsl3.hsl3_generator.configs.dcls_input import InputType
from hsl3.hsl3_generator.configs.dcls_output import OutputType

class ModuleParser:
    """ Class for parsing the JSON configuration to for a logic module. """

    def __init__(self, base_path):
        self._node_config: ConfigModule
        self.module_code = []
        
        self.base_path = base_path
        self.slot_base_path = 0
        self.slot_destination_port = 0

    ## create the configmodule from a json file

    def parse_json(self, file_content):
        root = json.loads(file_content)
        inputs = []
        outputs = []
        stores = []
        timers = []
        scripts = []
        
        translations = []
        
        for elem in root['module']['inputs']:
            list_item = ConfigInput(
                label=elem['label'],
                type=elem['type'],
                init_value=elem['init_value'],
                identifier=elem.get('identifier', ''),
                description=elem.get('description', '')
            )
            inputs.append(list_item)
        
        for elem in root['module']['outputs']:
            list_item = ConfigOutput(
                label=elem['label'],
                type=elem['type'],
                init_value=elem['init_value'],
                identifier=elem.get('identifier', ''),
                description=elem.get('description', '')
            )
            outputs.append(list_item)
        
        if 'stores' in root['module']:
            for elem in root['module']['stores']:
                list_item = ConfigStore(
                    type=elem['type'],
                    init_value=elem['init_value'],
                    identifier=elem.get('identifier', ''),
                    description=elem.get('description', '')
                )
                stores.append(list_item)
        
        if 'timers' in root['module']:
            for elem in root['module']['timers']:
                list_item = ConfigTimer(
                    identifier=elem.get('identifier', ''),
                    description=elem.get('description', '') 
                )
                timers.append(list_item)
        
        for elem in root['module']['scripts']:
            list_item = ConfigScript(
                filename=elem.get('filename', ''),
                folder=elem.get('folder', '')
            )
            scripts.append(list_item)
        
        if 'translations' in root['module']:
            for elem in root['module']['translations']:
                translation_inputs = []
                for ti in elem['translation_inputs']:
                    translation_input = ConfigTranslationInput(
                        label=ti['label']
                    )
                    translation_inputs.append(translation_input)


                translation_outputs = []
                for to in elem['translation_outputs']:
                    translation_output = ConfigTranslationOutput(
                        label=to['label']
                    )
                    translation_outputs.append(translation_output)

                translation = ConfigTranslation(
                    category=elem.get('category', ''),
                    language=elem.get('language', ''),
                    name=elem.get('name', ''),
                    translation_inputs=translation_inputs,
                    translation_outputs=translation_outputs
                )

                translations.append(translation)
        
        root['module']['inputs'] = inputs
        root['module']['outputs'] = outputs
        root['module']['stores'] = stores
        root['module']['timers'] = timers
        root['module']['scripts'] = scripts
        root['module']['translations'] = translations

        return ConfigModule(**root['module'])

    def load_config(self, config_project: ConfigProject) -> ConfigModule:
        # Return a base node configuration if the config does not exist.
        if not config_project.config_exists:
            return get_base_node_config(config_project)

        # Load the configuration from the project's config file.
        with open(config_project.config_file_path, 'r', encoding='utf-8') as yf:
            content = yf.read()
            return self.parse_yaml(content) if config_project.config_type == Type.YAML else  self.parse_json(content) 
           
    ## create the configmodule from a yaml file
    def parse_yaml(self, file_content):
        root = yaml.safe_load(file_content)
        if not isinstance(root, dict):
            raise TypeError("Invalid YAML format: expected a mapping at the root.")

        module = root.get('module')
        if not isinstance(module, dict):
            raise TypeError("Invalid YAML format: 'module' must be a mapping.")

        if isinstance(module.get('version_date'), date):
            module['version_date'] = module['version_date'].isoformat()

        required_lists = ('inputs', 'outputs', 'scripts')
        if any(not isinstance(module.get(key), list) for key in required_lists):
            raise TypeError("Invalid YAML format: 'module' must contain input, output, and script lists.")

        inputs = []
        outputs = []
        stores = []
        timers = []
        scripts = []

        translations = []

        for elem in module['inputs']:
            list_item = ConfigInput(
                label=elem['label'],
                type=elem['type'],
                init_value=elem['init_value'],
                identifier=elem.get('identifier', ''),
                description=elem.get('description', '')
            )
            inputs.append(list_item)

        for elem in module['outputs']:
            list_item = ConfigOutput(
                label=elem['label'],
                type=elem['type'],
                init_value=elem['init_value'],
                identifier=elem.get('identifier', ''),
                description=elem.get('description', '')
            )
            outputs.append(list_item)

        if 'stores' in module:
            for elem in module['stores']:
                list_item = ConfigStore(
                    type=elem['type'],
                    init_value=elem['init_value'],
                    identifier=elem.get('identifier', ''),
                    description=elem.get('description', '')
                )
                stores.append(list_item)

        if 'timers' in module:
            for elem in module['timers']:
                list_item = ConfigTimer(
                    identifier=elem.get('identifier', ''),
                    description=elem.get('description', '') 
                )
                timers.append(list_item)

        for elem in module['scripts']:
            list_item = ConfigScript(
                filename=elem.get('filename', ''),
                folder=elem.get('folder', '')
            )
            scripts.append(list_item)

        if 'translations' in module:
            for elem in module['translations']:
                translation_inputs = []
                for ti in elem['translation_inputs']:
                    translation_input = ConfigTranslationInput(
                        label=ti['label']
                    )
                    translation_inputs.append(translation_input)


                translation_outputs = []
                for to in elem['translation_outputs']:
                    translation_output = ConfigTranslationOutput(
                        label=to['label']
                    )
                    translation_outputs.append(translation_output)

                translation = ConfigTranslation(
                    category=elem.get('category', ''),
                    language=elem.get('language', ''),
                    name=elem.get('name', ''),
                    translation_inputs=translation_inputs,
                    translation_outputs=translation_outputs
                )

                translations.append(translation)

        module['inputs'] = inputs
        module['outputs'] = outputs
        module['stores'] = stores
        module['timers'] = timers
        module['scripts'] = scripts
        module['translations'] = translations

        return ConfigModule(**module)


    ## parse the module configuration to HSL3 format
    def parse_to_hsl(self, module_config: ConfigModule):
        self._node_config = module_config
        if not self._node_config:
            sys.exit("\033[91m{}\033[00m".format("No module configuration provided."))

        self._set_inputs_str()
        self._set_outputs_str()

        self._set_expert_info()
        self._set_translations()
        self._set_module_definition()

        self._set_module_inputs()
        self._set_module_stores()
        self._set_module_outputs()

        self._set_module_input_names()
        self._set_module_store_names()
        self._set_module_timer_names()
        self._set_module_output_names()

        self._set_module_scripts()

        return '\n'.join(self.module_code)

    
    def _set_expert_info(self):
        #Information for the HS/FS experts to easily identify the module and its structure in the HSL3 code
        expert_info = f'5000'                                                   # record type                               
        expert_info += f'|\"{self._node_config.category}\\{self._node_config.name}\"'   # Designation: Name of the block in the HS/FS Expert.
        expert_info += f'|{int(len(self._node_config.stores) > 0)}'                 # Remanent:	If this module is defined as remanent:
        expert_info += f'|{len(self._node_config.inputs)}'                          # Number of inputs
        expert_info += f'|{self._set_inputs_str()}'                                    # Input label names
        expert_info += f'|{len(self._node_config.outputs)}'                         # Number of outputs
        expert_info += f'|{self._set_outputs_str()}'                                   # Output label names
        expert_info += f'|\"{self._node_config.version}\"'                          # Version
        expert_info += f'|{self.slot_destination_port}'                         # No. of an input or 0 | Input used to specify the destination port for port forwarding.
        expert_info += f'|{self.slot_base_path}'                                # No. of an input or 0 | Input used to specify the base path for port forwarding.

        self.module_code.append(expert_info)

    def _set_inputs_str(self) -> str:
        for input in self._node_config.inputs:
            if input.type == InputType.BASE_PATH:
                self.slot_base_path = input.index
            if input.type == InputType.DESTINATION_PORT:
                self.slot_destination_port = input.index
        
        return '|'.join(map(lambda input: f'\"{input.label}\"', self._node_config.inputs))

    def _set_outputs_str(self) -> str:
        return '|'.join(map(lambda output: f'\"{output.label}\"', self._node_config.outputs))

    def _set_translations(self):
        for translation in self._node_config.translations:
            inputs_str = '|'.join(map(lambda input: f'\"{input.label}\"', translation.translation_inputs))
            outputs_str = '|'.join(map(lambda output: f'\"{output.label}\"', translation.translation_outputs))

            translation_definition = f'4999'                                                # record type
            translation_definition += f'|\"{translation.language}\"'                        # Language abbreviation	Text 2-digit language abbreviation of the respective language.
            translation_definition += f'|\"{translation.category}\\{translation.name}\"'    # Designation: Name of the block in the above mentioned language in the HS/FS Expert.
            translation_definition += f'|{inputs_str}'                                      # Translation of the input labels in the above mentioned language. The order corresponds to the order of the inputs defined in the module definition (5001).        
            translation_definition += f'|{outputs_str}'                                     # Translation of the output labels in the above mentioned language. The order corresponds to the order of the outputs defined in the module definition (5001).  

            self.module_code.append(translation_definition)

    def _set_module_definition(self):
        module_definition =  f'5001'                          # record type
        module_definition += f'|{len(self._node_config.inputs)}'   # Number of inputs
        module_definition += f'|{len(self._node_config.outputs)}'  # Number of outputs
        module_definition += f'|{len(self._node_config.timers)}'   # Number of timers
        module_definition += f'|{len(self._node_config.stores)}'   # Number of stores
        module_definition += f'|1'                             # Calculation at initialisation
        module_definition += f'|0'                             # Coded formula block | Indicates whether the block contains coded lines of type 5012.       
        module_definition += f'|\"HSL3.main.{self._node_config.context}\"' # A reference to the context of the module !!NEW IN HSL3!!
        
        self.module_code.append(module_definition)

    def _set_module_inputs(self):
        for input in self._node_config.inputs:
            initial_value = f'\"{input.init_value}\"' if input.type == InputType.STRING else input.init_value
            input_definition = f'5002'                  # record type
            input_definition += f'|{input.index}'       # Input index
            input_definition += f'|{initial_value}'     # Initial value of the input. The type depends on the input type (e.g. number, string, boolean).
            input_definition += f'|{1 if input.type == InputType.STRING else 0}'  # Is string: 1 if the input is of type string, otherwise 0.
            
            self.module_code.append(input_definition)

    def _set_module_stores(self):
        for store in self._node_config.stores:
            initial_value = f'\"{store.init_value}\"' if store.type == StoreType.STRING else store.init_value
            store_definition = f'5003'                  # record type
            store_definition += f'|{store.index}'       # Store index
            store_definition += f'|{initial_value}'     # Initial value of the store. The type depends on the store type (e.g. number, string, boolean).
            store_definition += f'|1'                   # Remanent 1.
            
            self.module_code.append(store_definition)
    
    def _set_module_outputs(self):
        for output in self._node_config.outputs:
            initial_value = f'\"{output.init_value}\"' if output.type == OutputType.STRING else output.init_value
            output_definition = f'5004'                  # record type
            output_definition += f'|{output.index}'      # Output index
            output_definition += f'|{initial_value}'     # Initial value of the output. The type depends on the output type (e.g. number, string, boolean).
            output_definition += f'|0'                   # Rounding to binary.
            output_definition += f'|1'                   # Calculation at initialisation (1: Send / 2: Send by Change)
            output_definition += f'|{1 if output.type == OutputType.STRING else 0}'  # Is string: 1 if the output is of type string, otherwise 0.
            
            self.module_code.append(output_definition)
    
    def _set_module_input_names(self):
        for input in self._node_config.inputs:
            input_name = f"\'{input.identifier}\'" if len(str(input.identifier)) > 0 else f"\'{input.label}\'"

            input_definition = f'5012'                          # record type
            input_definition += f'|0'                           # End after execution
            input_definition += f'|\"\"'                        # Condition
            input_definition += f'|\"HSL3.set_input_name({input.index}, { input_name })\"'  # Action
            input_definition += f'|\"\"'                        # Time formula
            input_definition += f'|0'                           # Pin - Output
            input_definition += f'|0'                           # Pin - Time memory
            input_definition += f'|0'                           # Pin - memory variable
            input_definition += f'|0'                           # Pin - Negated output

            self.module_code.append(input_definition)
    
    def _set_module_store_names(self):
        for store in self._node_config.stores:
            store_definition = f'5012'                          # record type
            store_definition += f'|0'                           # End after execution
            store_definition += f'|\"\"'                        # Condition
            store_definition += f'|\"HSL3.set_store_name({store.index}, \"{store.identifier}\")\"'  # Action
            store_definition += f'|\"\"'                        # Time formula
            store_definition += f'|0'                           # Pin - Output
            store_definition += f'|0'                           # Pin - Time memory
            store_definition += f'|0'                           # Pin - memory variable
            store_definition += f'|0'                           # Pin - Negated output)
            
            self.module_code.append(store_definition)
    
    def _set_module_timer_names(self):
        for timer in self._node_config.timers:
            timer_name = f"'{timer.identifier}'"
            timer_definition = f'5012'                          # record type
            timer_definition += f'|0'                           # End after execution
            timer_definition += f'|\"\"'                        # Condition
            timer_definition += f'|\"HSL3.set_timer_name({timer.index}, {timer_name})\"'  # Action
            timer_definition += f'|\"\"'                        # Time formula
            timer_definition += f'|0'                           # Pin - Output
            timer_definition += f'|0'                           # Pin - Time memory
            timer_definition += f'|0'                           # Pin - memory variable
            timer_definition += f'|0'                           # Pin - Negated output

            self.module_code.append(timer_definition)

    def _set_module_output_names(self):
        outputs = self._node_config.outputs
        for output in outputs:
            output_name = f"\'{output.identifier}\'" if len(str(output.identifier)) > 0 else f"\'{output.label}\'"
            output_definition = f'5012'                          # record type
            output_definition += f'|0'                           # End after execution
            output_definition += f'|\"\"'                        # Condition
            output_definition += f'|\"HSL3.set_output_name({output.index}, {output_name})\"'  # Action
            output_definition += f'|\"\"'                        # Time formula
            output_definition += f'|0'                           # Pin - Output
            output_definition += f'|0'                           # Pin - Time memory
            output_definition += f'|0'                           # Pin - memory variable
            output_definition += f'|0'                           # Pin - Negated output
            
            self.module_code.append(output_definition)
    
    def _extract_imports_ast(self, file_content):
        imports = []
        tree = ast.parse(file_content)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.append(node.module)
                elif node.level:
                    imports.extend(alias.name for alias in node.names if alias.name != '*')
        return imports

    def _topological_sort(self, dependencies):
        visited = set()
        temp_mark = set()
        result = []
        def visit(node):
            if node in temp_mark:
                raise ValueError('Circular dependency found!')
            else:
                if node not in visited:
                    temp_mark.add(node)
                    for dep in dependencies[node]:
                        visit(dep)
                    temp_mark.remove(node)
                    visited.add(node)
                    result.append(node)
        for node in dependencies:
            if node not in visited:
                visit(node)
        return result

    def _set_module_scripts(self):
        module_config = self._node_config
        if not module_config:
            return
        
        script_files = []
        dependencies = {}
        script_prefix = f'hsl3_{module_config.id}'
        
        for script in module_config.scripts:
            print(f'Processing script file: {script}')
            if script.folder:
                folder = os.path.join(str(self.base_path), script.folder)
                for filename in sorted(os.listdir(folder)):
                    if filename.startswith(script_prefix) and filename.endswith('.py'):
                        script_files.append(os.path.abspath(os.path.join(folder, filename)))
            if script.filename and script.filename.startswith(script_prefix):
                script_files.append(os.path.abspath(os.path.join(str(self.base_path), script.filename)))
        
        if len(script_files) == 0:
            raise Exception(f'No file with prefix {script_prefix} was found.')
        
        modules = {}
        for script_file in script_files:
            name = os.path.splitext(os.path.basename(script_file))[0]
            if name in modules and modules[name] != script_file:
                raise ValueError(f'Multiple scripts use module name {name}: {modules[name]}, {script_file}')
            modules[name] = script_file

        for name, script_file in modules.items():
            dependencies[script_file] = []
            with open(script_file, 'r', encoding='utf-8') as f:
                imports = self._extract_imports_ast(f.read())
            for imported_name in imports:
                imported_file = modules.get(imported_name)
                if imported_file and imported_file not in dependencies[script_file]:
                    dependencies[script_file].append(imported_file)
                    print(f'{name} imports {imported_name}')
        
        sorted_files = self._topological_sort(dependencies)
        print('Script load order: ' + ', '.join(os.path.splitext(os.path.basename(path))[0] for path in sorted_files))

        for script_file in sorted_files:
            with open(script_file, 'r', encoding='utf-8') as script_src:
                src = script_src.read()
               
                data = gzip.compress(src.encode(), mtime=0)
                data = data[:9] + b'\xff' + data[10:]
                encoded_src = base64.b64encode(data)
                # Definition of a formula block that loads the script content into the module. The script content is compressed and encoded in base64 to ensure it can be safely included in the HSL3 code.
                script_definition = f'5012'     # record type
                script_definition += f'|0'      # End after execution
                script_definition += f'|\"\"'   # Condition
                script_definition += f'|\"HSL3.load(\'{os.path.splitext(os.path.split(script_file)[(-1)])[0]}\', \'{encoded_src.decode()}\')\"'  # Formula
                script_definition += f'|\"\"'   # Time formula
                script_definition += f'|0'      # Pin - Output
                script_definition += f'|0'      # Pin - Time memory
                script_definition += f'|0'      # Pin - memory variable
                script_definition += f'|0'      # Pin - Negated output    
                self.module_code.append(script_definition)
