from .hsl3_slots import Hsl3Slots
from .hsl3_base_module import LogicModule
from .hsl3_generator.configs.dcls_module import ConfigModule
from .hsl3_generator.parsers.module import ModuleParser


class Hsl3WrapperModule():
    """ 
    Wrapper class to load the Logic Module and Framework
    This class is not part of the official HSL3 documentation.
    """

    def __init__(self, config_file: str, node: LogicModule, debug: bool = False) -> None:
        self.node = node
        self.debug = debug
        self.config: ConfigModule = self._open_config(config_file)
     
        self.node.fw.inputs = Hsl3Slots("inputs")
        self.node.fw.outputs = Hsl3Slots("outputs")
        self.node.fw.stores = Hsl3Slots("stores")
        self.node.fw.timers = Hsl3Slots("timers")

        self.node.fw.hs_set_timer_callback(node.on_timer) 
   
        self._set_slots()
        self.node.fw.load_store_values()
        self.node.on_init(self.node.fw.inputs, self.node.fw.stores)
    
    
    def set_input_value(self, key, value):
        """
            Function to mock the call from the HomeServer object to the logic node.
            Sets the input value in the context of the node and triggers the on_calc method of the node.
        """
        if self.debug:
            print(f"Setting input value for key: {key}, value: {value}")
        
        self.node.fw.hs_on_input(key, value.encode('iso-8859-15') if isinstance(value, str) else value)
        self.node.on_calc(self.node.fw.inputs)

    def get_output_value(self, key):
        """
            Function to mock the call from the HomeServer object to the logic node.
            Retrieves the output value from the context of the node.
        """
        if self.debug:
            print(f"Getting output value for key: {key}")
            
        return self.node.fw.outputs.get(key)
   
    def set_test_id(self, test_id: str):
        """
            Function to set the test ID for the logger.
        """
        if self.debug:
            print(f"Setting test ID: {test_id}")
    
    def _open_config(self, source_file) -> ConfigModule:
        """ Helper function to open the config file and parse it into a ConfigModule object. """

        config = None 
        if source_file.endswith(".json"):
            with open(source_file, "r", encoding="utf-8") as file:
                config = ModuleParser('').parse_json(file.read())
        elif source_file.endswith(".yaml"):
            with open(source_file, "r", encoding="utf-8") as file:
                config = ModuleParser('').parse_yaml(file.read())
        else:
            raise ValueError(f"Unsupported configuration file format: {source_file}")
        
        if config == None:
            raise ValueError(f"Could not parse JSON configuration from file: {source_file}")
        
        return config
        
    
    def _set_slots(self):
        """ Loads the slots defined in the config file into the HSL3 framework. """
        for input in self.config.inputs:
            if(isinstance(input.init_value, str)):
                input.init_value = input.init_value.encode("ascii")
            self.node.fw.inputs.hs_set(input)

        for output in self.config.outputs: 
            if(isinstance(output.init_value, str)):
                output.init_value = output.init_value.encode("ascii")
            self.node.fw.outputs.hs_set(output)

        for store in self.config.stores: 
            if(isinstance(store.init_value, str)):
                store.init_value = store.init_value.encode("ascii")
            self.node.fw.stores.hs_set(store)

        for timer in self.config.timers:
            self.node.fw.timers.hs_set(timer)
