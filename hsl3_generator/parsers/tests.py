import os
from os import path
from pathlib import Path
import sys

from hsl3.hsl3_generator.configs.dcls_module import ConfigModule
from hsl3.hsl3_generator.configs.dcls_project import ConfigProject


class TestfileParser:

    def __init__(self, config_project: ConfigProject, config_node: ConfigModule):
        self.project_config = config_project
        self.node_config = config_node

        test_folder = os.path.join(config_project.root, "tests")
        if not os.path.exists(test_folder):
            sys.exit('\033[91m{}\033[00m'.format(f"Test folder does not exist: {test_folder}"))

        if os.path.exists(os.path.join(test_folder, config_project.test_file)):
            user_input = input(f"Test file for {config_node.title} already exists. Do you want to overwrite it? (y/n): ")
            if user_input.lower() != 'y':
                print("Aborting test file creation.")
                return
        
        file_content = self._test_setup()

        with open(os.path.join(test_folder, config_project.test_file), 'w', encoding='utf-8') as f:
            f.write(file_content)

    def _test_setup(self) -> str:
        file_content = ""
        file_content += "import os\n"
        file_content += "import sys\n"
        file_content += "import threading\n"
        file_content += "import unittest\n"
        file_content += "\n"
        file_content += "from pathlib import Path\n"
        file_content += "from dotenv import load_dotenv\n"
        file_content += "\n"
        file_content += "ROOT_DIR = Path(__file__).resolve().parents[1]\n"
        file_content += f"SRC_DIR = ROOT_DIR / \"src\" / \"hsl3_{self.project_config.technical_name}\"\n"
        file_content += "\n"
        file_content += "load_dotenv(ROOT_DIR / \".env\")\n"
        file_content += "\n"
        file_content += "for path in (ROOT_DIR, SRC_DIR):\n"
        file_content += "\tif str(path) not in sys.path:\n"
        file_content += "\t\tsys.path.insert(0, str(path))\n"
        file_content += "\n"
        file_content += "from hsl3.hsl3 import Hsl3Framework\n"
        file_content += "from hsl3.hsl3_wrapper import Hsl3WrapperModule\n"
        file_content += f"from hsl3_{self.project_config.technical_name}.{self.project_config.python_file.replace('.py', '')} import LogicModule\n"
        file_content += "\n"
        file_content += f"MODULE = \"hsl3_{self.project_config.technical_name}.{self.project_config.python_file}\"\n"
        file_content += "\n"

        return file_content

   
    def _test_filecontent(self) -> str:

        file_content = "# Auto-generated Python file\n"
        file_content += "\n"
        file_content += "import os\n"
        file_content += "import sys\n"
        file_content += "import threading\n"
        file_content += "import unittest\n"
        file_content += "\n"
        file_content += "from pathlib import Path\n"
        file_content += "from dotenv import load_dotenv\n"
        file_content += "\n"
        file_content += "ROOT_DIR = Path(__file__).resolve().parents[1]"
        file_content += "\n"
        file_content += "from hsl3.hsl3 import HSL3\n"
        file_content += "from hsl3.hsl3_wrapper import Hsl3WrapperNode\n"
        file_content += f"from {str(self.node_config.scripts[0].filename).replace('.py', '')} import LogicModule\n"
        file_content += "\n"
        file_content += f"json_file = \"{self.project_config.json_file}\"\n"
        file_content += "\n"
        file_content += "def main():\n"
        file_content += "\n"
        file_content += "\tif sys.platform == \"win32\":\n"
        file_content += "\t\tos.system('cls')\n"
        file_content += "\telse:\n"
        file_content += "\t\tos.system('clear')\n"
        file_content += "\n"
        file_content += f"\tprint(\" === Starting test for {self.project_config.title} === \")\n"
        file_content += "\tprint(\"\")\n"
        file_content += "\n"
        file_content += f"\thsl3 = HSL3(\"{ str(self.node_config.hsl_filename).replace('.hsl', '') }\")\n"
        file_content += "\tlogic_module = LogicModule(hsl3)\n"
        file_content += f"\twrapper_node = Hsl3WrapperNode(ROOT_DIR, json_file, logic_module)\n"
        file_content += "\tif (wrapper_node.module is not None):\n"
        file_content += "\t\thsl3.config = wrapper_node.module\n"
        file_content += "\n"
        file_content += self._set_inputs()
        file_content += "\n"
        file_content += "\tprint(\"\")\n"
        file_content += "\n\tprint(\" === DEBUG LOG ===\")\n"
        file_content += "\tprint(\"\")\n"
        file_content += "\n"
        file_content += "\tlogic_module.debug.print_log()\n"
        file_content += "\n"
        file_content += "\n"
        file_content += "if __name__ == \"__main__\":\n"
        file_content += "\tmain()\n"

        return file_content
    
    def _set_inputs(self) -> str:
        file_content = ""

        for input in self.node_config.inputs:
            input_value = '\"' + str(input.init_value) + '\"' if input.type.upper() == 'STRING' else input.init_value
            file_content += f"\twrapper_node.set(\"{input.identifier}\", {input_value})\n"

        return file_content