from dataclasses import dataclass, field
import json
from typing import List, Optional
from datetime import datetime, date

import yaml

from hsl3.hsl3_generator.configs.dcls_project import ConfigProject, Type
from hsl3.hsl3_generator.configs.dcls_output import ConfigOutput, OutputType
from hsl3.hsl3_generator.configs.dcls_input import ConfigInput, InputType
from hsl3.hsl3_generator.configs.dcls_store import ConfigStore, StoreType
from hsl3.hsl3_generator.configs.dcls_timer import ConfigTimer
from hsl3.hsl3_generator.configs.dcls_script import ConfigScript
from hsl3.hsl3_generator.configs.dcls_translation import ConfigTranslation, ConfigTranslationInput, ConfigTranslationOutput

def get_base_node_config(config_project: ConfigProject) -> 'ConfigModule':
    node_config = ConfigModule(
        id=config_project.id,
        name=config_project.name,
        description="This is a description for the module.",
        warning="",
        note="0.1.0 | " + datetime.now().strftime('%d-%m-%Y') + " | initial version",
        category=config_project.category,
        context=config_project.context,
        hsl_filename=config_project.node_file,
    )
    
    input = ConfigInput(
        label="Input 01",
        init_value=b"",
        type=InputType.STRING,
        identifier="IN01",
        description="This is a description for Input 01"
    )
    node_config.inputs.append(input)
    
    output = ConfigOutput(
        label="Output 01",
        init_value=b"",
        type=OutputType.STRING,
        identifier="OUT01",
        description="This is a description for Output 01"
    )
    node_config.outputs.append(output)

    store = ConfigStore(
        type=StoreType.STRING,
        identifier="STORE01",
        init_value=b"",
        description="This is a description for Store 01"
    )
    node_config.stores.append(store)
    
    timer = ConfigTimer(
        identifier="TIMER01",
        description="This is a description for Timer 01"
    )
    node_config.timers.append(timer)
    
    node_config.scripts = []

    translationInput = ConfigTranslationInput(
        label="Translation Input 01"
    )
    translationOutput = ConfigTranslationOutput(
        label="Translation Output 01"
    )
    translation = ConfigTranslation(
        category=config_project.category,
        language="EN",
        name="English",
        translation_inputs=[translationInput],
        translation_outputs=[translationOutput]
    )
    node_config.translations.append(translation)

    return node_config


@dataclass
class ConfigModule:

    id: str
    name: str
    title: str = ''
    version: str = "0.1.0"
    version_date: Optional[str] = datetime.now().strftime('%Y-%m-%d')
    category: str = 'IOT Device Data'
    context: str = ''

    description: str = ''
    note: str = ''
    warning: str = ''

    inputs: List[ConfigInput]= field(default_factory=list)
    outputs: List[ConfigOutput]= field(default_factory=list)
    scripts: List[ConfigScript]= field(default_factory=list)
    stores: List[ConfigStore] = field(default_factory=list)
    timers: List[ConfigTimer] = field(default_factory=list)
    translations: List[ConfigTranslation] = field(default_factory=list)
    
    hsl_filename: Optional[str] = ''