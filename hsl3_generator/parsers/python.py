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

        load_store = "".join(
            f"        store{store.index} = store.get({store.identifier or store.index!r}).value\n"
            for store in config.stores
        )
        input_keys = [input.identifier or input.index for input in config.inputs]
        set_logging = '\n'.join([
            f'if(value == 1):',
            f'                self.do_debug = True',
            f'                self.logger = self.fw.get_logger(level=logging.ERROR)',
            f'                #TODO: update logger to imported files if needed.',
            f'            else:',
            f'                self.do_debug = False',
            f'                self.logger = self.fw.get_logger(level=logging.INFO)'
        ])

        handlers = "\n".join(
            f"        if index_or_key == {key!r}:\n"
            f"            { set_logging if key == 'ENABLE_LOGGING' else 'pass'}"
            for key in input_keys
        ) or "        pass"
        outputs = "".join(
            f"            {output.identifier or output.index!r},\n"
            for output in config.outputs
        )

        python_content += f"""
import logging


class LogicModule:

    def __init__(self, hsl3):
        self.fw = hsl3
        self.do_debug = False
        self.debug = self.fw.create_debug_section()
        self.logger = self.fw.get_logger(level=logging.ERROR)
        self.input_values = []
        {'self.stores = []' if config.stores else ''}
        {'self.timers = []' if config.timers else ''}
        self.output_values = [
{outputs}        ]

    def on_init(self, inputs, store):
        \"\"\"
        Initialize the module with input connections and store information
        Args:
            inputs: Hsl3Slots object containing input slot definitions
            store: Hsl3Slots object containing the storage object for maintaining state (for this node unused)
        \"\"\"

{load_store}
        for key in inputs.keys():
            # .keys() returns both indexes and keynames
            if key in {input_keys!r}:
                pass

    def on_calc(self, inputs):
        \"\"\"
        Calculate called if any new input is received by the logic node.

        Args:
            inputs:  Hsl3Slots object containing input slot definition
        \"\"\"

        for key in {input_keys!r}:
            if inputs.changed(key):
                self.process_input(key, inputs.get(key).value)

    def on_timer(self, timer):
        \"\"\" Timers \"\"\"
        pass

    def process_input(self, index_or_key, value):
        \"\"\"Process an input value for the given index or key.\"\"\"
        if self.do_debug:
            self.debug.set(index_or_key, value)

        if isinstance(value, bytes):
            value = value.decode('iso-8859-1')

{handlers}

    def set_output(self, index_or_key, value):
        \"\"\"Set an output value for the given index or key.\"\"\"
        if self.do_debug:
            self.debug.set(index_or_key, value)

        if isinstance(value, str):
            value = value.encode('iso-8859-1')

        self.fw.set_output(index_or_key, value)

"""

        with open(python_file, 'w', encoding='utf-8') as f:
            f.write(python_content)
