# gira-hsl3-framework

HSL3 is a Python framework and generator for developing Gira HomeServer / FacilityServer logic nodes. It provides configuration dataclasses, a JSON-to-project generator, slot abstractions, and local test stubs that make a logic node runnable outside the Gira firmware.

> **Early development:** the framework is under active development. Please test generated HSL and HTML output before deployment.

> **Independent project:** this repository is not affiliated with, endorsed by, or supported by Gira Giersiepen GmbH & Co. KG or its affiliates. Gira and related product names are trademarks of their respective owners.

## Requirements

- Python 3.9.6 for local development
- The HSL3 runtime is pinned to Python 3.9.6 on the HomeServer / FacilityServer
- The framework folder must be located in the logic-node project as `hsl3/`
- `PyYAML` and `python-dotenv` for the generator

Install generator dependencies with:

```bash
uv add --dev pyyaml python-dotenv
```

## Project layout

The logic-node ID is a five-digit number and the project name is hyphenated:

```text
12345-my-project/
├── hsl3/                         # This framework
├── src/
│   ├── config_my-project.json
│   ├── hsl3_12345_my_project.py
│   └── 12345_my_project.hsl     # Build output
├── tests/
│   └── test_12345_my_project.py
├── README.md
└── LICENSE
```

The generator derives the project files from the five-digit ID and project name.

## Quick start

> Reserving your own public Logic node numbers can be requested from [DaCom Database Computing GmbH](http://www.dacom-ha.de)

1. Scaffold the project by placing a copy in the root of your new Logic Node Project and run the command:
```
python3 hsl3/hsl3_generator/generator.py -new
```
Follow the steps in the terminal to set the project basics. Options include:
 - Create a base JSON
 - Create a project Python file
 - Create and build the test folder and file.

> The provided file naming is the according to the convention of GIRA. For this package naming the folder coorrectly is most important. The hsl file should not be renamed after generation.

## Generate Logic Node

Generating the final Logic Node is similar to the initial file generation.

```
python3 hsl3/hsl3_generator/generator.py -build
```
Again follow the steps in the terminal. You will be requested to build the HSL file and the HTML documentation file.

** WARNING ** The files will be overwritten after confirmation.

## CLI options

- `-n, --new`: Start the interactive project setup.
- `-s, --script`: Rebuild the generated base Python script from the existing configuration.
- `-b, --build`: Ask to build the `.hsl` file and HTML documentation.
- `-t, --test`: Create or rebuild the test file.
- `-d, --debug`: Enable colored debug output in the generator.
- `--toyaml`: Convert the existing JSON configuration to YAML.
- `--tojson`: Convert the existing YAML configuration to JSON.

Exactly one action should be selected. Run the generator from the project root.

The project root directory must use the `hsl3-<project-name>` format. Generator files are written below `src/hsl3_<project_name>/`, and test files are written in `tests/`.

## YAML and JSON configuration

YAML is the default configuration format for newly created projects. JSON remains supported, and the generator can convert between the formats.

During `--new`, the generator asks whether to create YAML or JSON configuration and writes the selected file as:

```text
src/hsl3_my_project/config_my_project.yaml
src/hsl3_my_project/config_my_project.json
```

If both files exist, the generator uses YAML and warns that only one configuration file should remain.

Convert formats with:

```bash
python3 hsl3/hsl3_generator/generator.py --toyaml
python3 hsl3/hsl3_generator/generator.py --tojson
```

Conversion requires the source format to exist and the target format to be absent. For example, `--toyaml` requires `config_<name>.json` and no existing `config_<name>.yaml`.

### YAML configuration

YAML uses the same `module` structure as JSON:

```yaml
module:
  id: "12345"
  name: My Project
  title: 12345 - My Project
  version: 0.1.0
  version_date: "2026-11-29"
  description: Example logic node
  warning: ""
  note: ""
  category: IOT Device Data
  context: my_project
  hsl_filename: 12345_my_project.hsl
  inputs:
    - type: NUMBER
      identifier: IN01
      init_value: 0
      label: Temperature
      description: Temperature in degrees
  outputs:
    - type: NUMBER
      identifier: OUT01
      init_value: 0.0
      sbc: s
      label: Temperature
      description: Calculated temperature
  stores: []
  timers: []
  scripts:
    - filename: hsl3_12345_my_project.py
  translations: []
```

YAML block scalars keep multiline `description`, `warning`, and `note` values readable. In the generated HTML, consecutive newlines in the module description become `<br>` tags, while single newlines remain normal HTML whitespace. Explicit HTML tags remain available for other formatting.

The build workflow can update semantic versions interactively:

- `0`: do not update the version
- `1`: major update
- `2`: minor update
- `3`: patch update

It also can append a dated release note to `note` for the selected YAML or JSON configuration.

## JSON configuration

The generator prefers YAML when it exists and otherwise loads the JSON configuration in `src/`. JSON remains useful as an interchange and conversion format.

```json
{
  "module": {
    "id": "12345",
    "name": "My Project",
    "version": "0.1.0",
    "version_date": "2026-11-29",
    "description": "Example logic node",
    "warning": "",
    "note": "",
    "category": "IOT Device Data",
    "context": "my_project",
    "hsl_filename": "12345_my_project.hsl",
    "inputs": [],
    "outputs": [],
    "stores": [],
    "timers": [],
    "scripts": [
      {
        "filename": "hsl3_12345_my_project.py"
      }
    ],
    "translations": []
  }
}
```

### Inputs

Supported input types are `number`, `string`, `base_path`, and `destination_port`.

```json
{
  "type": "number",
  "identifier": "IN01",
  "init_value": 0,
  "label": "Temperature",
  "description": "Temperature in degrees"
}
```

String inputs are represented as bytes by the local framework.

### Outputs

Supported output types are `number` and `string`.

```json
{
  "type": "number",
  "identifier": "OUT01",
  "init_value": 0.0,
  "sbc": "s",
  "label": "Temperature",
  "description": "Calculated temperature"
}
```

`sbc` controls the generated module's send-by-change helper. Use `"s"` to send on every call, or another value to send only when the output value changes.

### Stores

Supported store types are `number` and `string`.

```json
{
  "type": "number",
  "identifier": "STORE01",
  "init_value": 0.0,
  "label": "Last value",
  "description": "Most recently calculated value"
}
```

### Timers

```json
{
  "identifier": "TIMER01",
  "description": "Heartbeat timer"
}
```

Timer callbacks are invoked through `on_timer(timers)`.

## Implementing a logic module

Generated modules expose a small lifecycle API:

```python
class LogicModule:
    def __init__(self, hsl3):
        self.fw = hsl3

    def on_init(self, inputs, stores):
        pass

    def on_calc(self, inputs):
        pass

    def on_timer(self, timers):
        pass
```

- `on_init(inputs, stores)` runs during local wrapper initialization.
- `on_calc(inputs)` runs when `Hsl3WrapperModule.set_input_value()` delivers an input.
- `on_timer(timers)` runs when a timer expires in the local framework.

Slots can be accessed by ID or identifier:

```python
temperature = inputs.value("IN01")
temperature_changed = inputs.changed("IN01")
```

Set outputs and stores through the framework:

```python
if temperature is not None:
    self.fw.set_output("OUT01", temperature)

self.fw.set_store("STORE01", temperature)
```

HSL firmware values do not support Python `str` values for outputs or stores. Encode text as `bytes` (for example, `text.encode("iso-8859-15")`) before sending it.

Set or stop a timer by identifier or index:

```python
self.fw.set_timer("TIMER01", 60)
self.fw.set_timer("TIMER01", 0)
```

## Local testing

The test wrapper provides an executable approximation of the HSL3 runtime:

```python
from hsl3.hsl3 import Hsl3Framework
from hsl3.hsl3_wrapper import Hsl3WrapperModule

hsl3 = Hsl3Framework("12345_my_project")
logic_module = LogicModule(hsl3)
wrapper = Hsl3WrapperModule("src/config_my-project.json", logic_module)
hsl3.config = wrapper.config

wrapper.set_input_value("IN01", 21.5)
print(wrapper.get_output_value("OUT01").value)
```

`--build` generates a test file that imports the module from `src/`, initializes `Hsl3WrapperModule`, feeds each input with its initial value, and prints the debug section.

## Framework API

Important public APIs include:

- `Hsl3Framework.set_output(index_or_key, value)`
- `Hsl3Framework.set_store(index_or_key, value)`
- `Hsl3Framework.set_timer(index_or_key, seconds)`
- `Hsl3Framework.run_in_context(callback, params)`
- `Hsl3Framework.create_debug_section()`
- `Hsl3Slots.value(index_or_key)`
- `Hsl3Slots.changed(index_or_key)`
- `Hsl3Slots.get(index_or_key)`
- `Hsl3WrapperModule.set_input_value(key, value)`
- `Hsl3WrapperModule.get_output_value(key)`

Methods whose names begin with `hs_` are local/framework integration hooks and are not part of the public logic-node API.

## Available Python libraries

Python 3.9.6 logic nodes can use the HomeServer / FacilityServer Python environment. The runtime provides the standard library modules listed below, together with the listed external libraries.

### Standard library

**Built-in functions and exceptions**

`print`, `len`, `sum`, `map`, `zip`, `range`, `int`, `float`, `str`, `list`, `dict`, `set`, `tuple`, `type`, `ValueError`, `TypeError`, `KeyError`, `IndexError`

**Numeric and data modules**

`math`, `cmath`, `decimal`, `fractions`, `random`, `statistics`, `numbers`, `array`, `heapq`, `bisect`, `weakref`, `types`, `copy`, `pprint`, `reprlib`, `enum`

**Collections and text**

`collections`, `collections.abc`, `string`, `re`, `textwrap`, `difflib`, `unicodedata`, `stringprep`, `readline`

**Files and directories**

`os`, `os.path`, `pathlib`, `io`, `fileinput`, `stat`, `filecmp`, `tempfile`, `glob`, `fnmatch`, `linecache`, `shutil`

**Persistence and compression**

`pickle`, `copyreg`, `shelve`, `marshal`, `dbm`, `sqlite3`, `zlib`, `gzip`, `bz2`, `lzma`, `zipfile`, `tarfile`

**File formats and cryptography**

`csv`, `configparser`, `json`, `plistlib`, `netrc`, `xdrlib`, `hashlib`, `hmac`, `secrets`

**Networking and structured data**

`time`, `argparse`, `getopt`, `logging`, `getpass`, `curses`, `platform`, `errno`, `ctypes`, `signal`, `resource`, `subprocess`, `socket`, `ssl`, `select`, `asyncio`, `asyncore`, `asynchat`, `email`, `base64`, `binascii`, `quopri`, `html`, `html.parser`, `xml.etree.ElementTree`, `xml.dom`, `xml.sax`

**Development and runtime**

`unittest`, `doctest`, `pdb`, `trace`, `timeit`, `profile`, `cProfile`, `sys`, `traceback`, `warnings`, `gc`, `inspect`, `atexit`, `faulthandler`, `threading`, `multiprocessing`, `concurrent.futures`, `queue`, `_thread`, `importlib`, `pkgutil`, `modulefinder`, `runpy`, `zipimport`

**Other modules**

`tkinter`, `tkinter.ttk`, `tkinter.scrolledtext`, `audioop`, `wave`, `chunk`, `colorsys`, `imghdr`, `sndhdr`, `abc`, `contextlib`, `dataclasses`, `functools`, `itertools`, `operator`, `typing`, `uuid`, `zoneinfo`

### External libraries

The following external libraries are available in the HSL3 runtime:

- `requests`
- `websockets (12.x)`
- `beautifulsoup4`
- `pytz`
- `python-dateutil`
- `pymodbus`

## Generator metadata

Copy `.env.example` to `.env` in the project root and set:

```dotenv
HSL3_AUTHOR="Your name"
HSL3_DISCLAIMER="Your disclaimer"
```

The generator writes these values into comments in newly generated Python files. Existing Python files are not updated automatically. Use `\n` in a double-quoted value for multiple lines. If `.env` is missing or unreadable, the generator leaves these fields blank and prints a warning.

Generated Python scaffolding includes input handlers and an output identifier
list based on the configuration, along with debug and output helpers. It is
starter code and does not implement node-specific behavior. String values in
the helpers use ISO-8859-1 encoding.

## Store persistence

The local framework persists store values to `logic-node-stores.json` in the current working directory. `Hsl3WrapperModule` restores saved values before calling `on_init`, and `Hsl3Framework.set_store()` writes updates back to the file.

Generated HSL store records are marked remanent for persistence in the HomeServer runtime.

## HTTP test server

`hsl3_server.simple_http_server()` starts a local HTTP server for testing callback-based integrations:

```python
from hsl3.hsl3_server import simple_http_server

server, thread = simple_http_server(callback=my_callback, port=8080)
```

## Public logic-node numbers

Public logic-node IDs are assigned by DaCom Database Computing GmbH. Reserve an ID before publishing a public logic node.
