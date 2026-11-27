global debug_mode

__version__ = '0.2.0'
__author__ = 'Martin Welgraven'

import os
import subprocess
import sys


try:
    import yaml
    import dotenv
except ImportError as e:
    sys.exit("\033[91m{}\033[00m".format("\nPlease add PyYAML 'uv add --dev pyyaml' and python-dotenv 'uv add --dev python-dotenv   '\n"))


ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import argparse
from hsl3.hsl3_generator.parsers.project import ProjectParser
from hsl3.hsl3_generator.configs.dcls_project import ConfigProject

def debug(msg):
    if debug_mode:
        print(msg)

def setup():
    parser = argparse.ArgumentParser(description=f'Generator (v{__version__}) for the generation of HSL3 logic blocks.')
    
    parser.add_argument('-n', '--new', action='store_true', help='Triggers a series of questions to create a new project')
    parser.add_argument('-s', '--script', action='store_true', help='Rebuild the base python file')
    parser.add_argument('-b', '--build', action='store_true', help='Triggers a series of questions to build the project to a HSL file and generate the documentation')
    parser.add_argument('-d', '--debug', action='store_true', help='Enables debug output')
    parser.add_argument('-t', '--test', action='store_true', help='Creates the test file for the project')
    parser.add_argument('--toyaml', action='store_true', help='Converts the config file to YAML')
    parser.add_argument('--tojson', action='store_true', help='Converts the config file to JSON')
            
    args = parser.parse_args()

    if args.new == True:
        return 'new'
    elif args.script == True:
        return 'script'
    elif args.build == True:
        return 'build'
    elif args.test == True:
        return 'test'
    elif args.toyaml == True:
        return 'toyaml'
    elif args.tojson == True:
        return 'tojson'
    else:
        # Will never be reached error handling takes part in the parser above
        exit("\033[91m{}\033[00m".format("\nNo valid action provided. Please use '-n/--new' to create a new project or '-b/--build' to build the project."))

def main():
    global debug_mode
    debug_mode = True

    debug('Debug mode is enabled.')
    debug(f'Generator version: {__version__}')

    project_config = ConfigProject(root=ROOT_DIR)
    ProjectParser(project_config, setup())
   

if __name__ == '__main__':
    subprocess.run(["cmd", "/c", "cls"], check=False) if os.name == 'nt' else subprocess.run(["clear"], check=False)
    print('\n')
    print(f'Creating HSL3 Logic Block')
    print(f'=========================')
    main()
    print(f'=========================')
    print('\n')