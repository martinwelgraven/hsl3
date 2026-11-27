from pathlib import Path
import warnings

from dotenv import dotenv_values

from hsl3.hsl3_generator.configs.dcls_module import ConfigModule

METADATA_FILE = Path(__file__).resolve().parents[2] / ".env"

class PythonfileParser:
    """ Class for handling the generation of Python code for a logic module. """
    
    def write_first_python(self, python_file: str, config: ConfigModule):
        if METADATA_FILE.is_file():
            metadata = dotenv_values(METADATA_FILE)
        else:
            warnings.warn(f"Metadata file not found: {METADATA_FILE}; author and disclaimer will be blank.")
            metadata = {}

        def header_field(label: str, value: str) -> str:
            lines = value.splitlines() or [""]
            return f"# {label}: {lines[0]}\r\n" + "".join(f"# {line}\r\n" for line in lines[1:])

        python_content = f'# Auto-generated Python file\r\n'
        python_content += f'# Logic Node: {config.title}\r\n'
        python_content += header_field("Author", metadata.get("HSL3_AUTHOR") or "")
        python_content += f'# Description: \r\n'
        python_content += f'# INFO: \r\n'
        python_content += header_field("DISCLAIMER", metadata.get("HSL3_DISCLAIMER") or "") + '\r\n'

        load_store = "\n".join([f"store{store.index} = store['{store.identifier}'].value" for store in config.stores])
        changed_inputs = "\n".join([f"        if inputs.changed('{input.identifier}'):  \n            pass" for input in config.inputs])
        
        nl = '\n'
        nt = '\t\t\t'
        python_content += f"""
class LogicModule:

    def __init__(self, hsl3):
        self.fw = hsl3
        self.debug = self.fw.create_debug_section()
        self.input_values = []
        { 'self.stores = []' if len(config.stores) > 0 else '' }
        { 'self.timers = []' if len(config.timers) > 0 else '' }
        
        self.output_values =  {{{ nl + nt + (',' + nl + nt).join([f"{output.index } : '{output.identifier}'" for output in config.outputs]) }}}

    def on_init(self, inputs, store):
        \"\"\"
        Initialize the module with input connections and store information
        Args:
            inputs: Hsl3Slots object containing input slot definitions
            store: Hsl3Slots object containing the storage object for maintaining state (for this node unused)
        \"\"\"

        {load_store}\n
        for key in inputs.keys():
            # .keys() returns both indexes and keynames
            if key in [{', '.join([f"'{input.identifier}'" for input in config.inputs])}]:
                pass

    def on_calc(self, inputs):
        \"\"\"
        Calculate called if any new input is received by the logic node.

        Args:
            inputs:  Hsl3Slots object containing input slot definition
        \"\"\"

{changed_inputs}

    def on_timer(self, timer):
        \"\"\" Timers \"\"\"
        pass

"""

        with open(python_file, 'w', encoding='utf-8') as f:
            f.write(python_content)
