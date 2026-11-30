import os
import sys

from hsl3.hsl3_generator.configs.dcls_module import ConfigModule
from hsl3.hsl3_generator.configs.dcls_output import ConfigOutput
from hsl3.hsl3_generator.configs.dcls_project import ConfigProject


class TestfileParser:

    def __init__(self, config_project: ConfigProject, config_node: ConfigModule):
        self.project_config = config_project
        self.node_config = config_node

        test_folder = os.path.join(config_project.root, "tests")
        if not os.path.exists(test_folder):
            sys.exit('\033[91m{}\033[00m'.format(f"Test folder does not exist: {test_folder}"))

        if os.path.exists(os.path.join(test_folder, config_project.test_file)):
            user_input = input(f"Test file for {config_node.title} already exists. Do you want to overwrite it? (Y/N): ")
            if user_input.lower() != 'y':
                print("Aborting test file creation.")
                return
        
        file_content = self._test_setup()
        file_content += self._test_module_create()
        file_content += self._test_class()
        file_content += self._test_main()

        with open(os.path.join(test_folder, config_project.test_file), 'w', encoding='utf-8') as f:
            f.write(file_content)

    def _test_setup(self) -> str:
        file_content = "# Auto-generated Python file\n"
        file_content += "\n"
        file_content += "import os\n"
        file_content += "import sys\n"
        file_content += "import subprocess\n"
        file_content += "import threading\n"
        file_content += "import unittest\n"
        file_content += "\n"
        file_content += "from pathlib import Path\n"
        file_content += "from dotenv import load_dotenv\n"
        file_content += "from typing import Any, cast\n"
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
        file_content += "from hsl3.hsl3_generator.configs.dcls_project import ConfigProject\n"
        file_content += "\n"
        file_content += f"MODULE = \"hsl3_{self.project_config.technical_name}.{self.project_config.python_file.replace('.py', '')}\"\n"
        file_content += "\n"
        file_content += f"TYPE = \"{self.project_config.config_type}\"\n"
        file_content += f"CONFIG = \"{self.project_config._config_file}\"\n"

        return file_content


    def _test_module_create(self) -> str:
        framework_name = self.project_config.id + "_" + self.project_config.technical_name

        file_content = "\n\n"
        file_content += "def create_test_module():\n"
        file_content += "\t\"\"\"Create an initialized framework and wrapper for the logic node.\"\"\"\n"
        file_content += f"\tframework = Hsl3Framework(\"{framework_name}\")\n"
        file_content += "\tlogic_module = LogicModule(framework)\n"
        file_content += "\n"
        file_content += "\tproject = ConfigProject(str(ROOT_DIR))\n"
        file_content += "\tproject.set_config()\n"
        file_content += "\n"
        file_content += "\tif not project.config_exists:\n"
        file_content += "\t\traise RuntimeError(\"Project configuration does not exist.\")\n"
        file_content += "\n"
        file_content += "\tconfig_file = SRC_DIR / project.config_file_name\n"
        file_content += "\n"
        file_content += "\twrapper = Hsl3WrapperModule(str(config_file), cast(Any, logic_module), debug=True)\n"
        file_content += "\tframework.config = wrapper.config\n"
        file_content += "\treturn framework, wrapper\n"        
        return file_content

    def _test_class(self) -> str:
        filecontent = "\n\n"
        filecontent += "class TestLgWebOsRemote(unittest.TestCase):\n"
        filecontent += self.class_setup_class()
        filecontent += self.class_teardown_class()
        filecontent += self.class_setup()
        filecontent += self.class_output()
        return filecontent

    def class_setup_class(self) -> str:
        filecontent = "\n\n"
        filecontent += "\t@classmethod\n"
        filecontent += "\tdef setUpClass(cls):\n"
        filecontent += "\t\t\"\"\"Start a local HTTP server shared by the test class.\"\"\"\n"
        filecontent += "\n"
        filecontent += "\t\tpass\n"
        return filecontent
    
    def class_teardown_class(self) -> str:
        filecontent = "\n\n"
        filecontent += "\t@classmethod\n"
        filecontent += "\tdef tearDownClass(cls):\n"
        filecontent += "\t\t\"\"\"Stop the shared HTTP server and release its resources.\"\"\"\n"
        filecontent += "\n"
        filecontent += "\t\tpass\n"
        return filecontent

    def class_setup(self) -> str:
        filecontent = "\n\n"
        filecontent += "\tdef setUp(self):\n"
        filecontent += "\t\t\"\"\"Create a fresh health check module and inputs for each test.\"\"\"\n"
        filecontent += "\n"
        filecontent += "\t\tself.framework, self.wrapper = create_test_module()\n"
        filecontent += "\t\tself.inputs = self.framework.inputs\n"
        filecontent += "\n"
        return filecontent

    def class_output(self) -> str:
        i=0
        outputs_text = []
        for output in self.node_config.outputs:
            if isinstance(output, ConfigOutput):
                outputs_text.append(f"\t\t\tself.wrapper.get_output_value(\"{output.identifier}\").value,\n")


        filecontent =  "\n\n"
        filecontent += "\tdef outputs(self):\n"
        filecontent += "\t\t\"\"\"Return the values set on the output of the host check logic node.\"\"\"\n"
        filecontent += "\n"
        filecontent += "\n"
        filecontent += f"\t\treturn ( \n {''.join(outputs_text)}\t\t)\n"
        filecontent += "\n"
        return filecontent
    
    def _test_main(self) -> str:
        filecontent = "\n\n\n"
        filecontent += "if __name__ == \"__main__\":\n"
        filecontent += "\tsubprocess.run([\"cmd\", \"/c\", \"cls\"], check=False) if os.name == 'nt' else subprocess.run([\"clear\"], check=False)\n"
        filecontent += "\tprint('\\n')\n"
        filecontent += "\tprint(f'Starting Testrun for LG WebOS Remote')\n"
        filecontent += "\tprint(f'=========================')\n"
        filecontent += "\tunittest.main(exit=False)\n"
        return filecontent