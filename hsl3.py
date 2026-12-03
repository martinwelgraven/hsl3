

from typing import Callable, Union

from .hsl3_debug_section import Hsl3DebugSection
from .hsl3_logger import Hsl3Logger
from .hsl3_slots import Hsl3Slots
from .hsl3_generator.configs.dcls_module import ConfigModule
import threading
import logging
import json

STORE_VALUES_FILE = "logic-node-stores.json"

class Hsl3Framework:
    """ 
        A dummy class of the HSL3 Framework. 
        Methods starting with 'hs' are methodes called by the HomeServer/FS system and not part of the official HSL3 documentation.
        Other methods are specified in the documentation and can be called by the logic node.
    """

    def __init__(self, name: str):
        """ Initialize the HSL3 logic generator """
        self.name = name
        self.inputs: Hsl3Slots
        self.stores: Hsl3Slots
        self.outputs: Hsl3Slots
        self.timers: Hsl3Slots
        self.testid = ''

        self.config: Union[ConfigModule, None] = None

        self.timer_callback: Union[Callable[[Hsl3Slots], None], None] = None
        self.active_timers: dict[str, threading.Timer] = {}

    def hs_set_timer_callback(self, callback: Callable[[Hsl3Slots], None]):
        """ Called on load of the Logic Node and sets a reference to the on_timer callback function for timers. """
        self.timer_callback = callback

    def hs_set_slots(self, inputs: Hsl3Slots, stores: Hsl3Slots, outputs: Hsl3Slots, timers: Hsl3Slots):
        """ Set the slots for inputs, stores, outputs, and timers. """
        self.inputs = inputs
        self.stores = stores
        self.outputs = outputs
        self.timers = timers
    
    def hs_on_input(self, index_or_key: Union[str, int], value: Union[float, int, bytes]):
        """ Called by the HomeServer/FS system when an input value is received. """    
        if index_or_key in self.inputs.keys():
            self.inputs.get(index_or_key).value = value
        elif index_or_key in self.stores.keys():
            self.stores.get(index_or_key).value = value
        else:
            raise KeyError(f"Key {index_or_key} not found.")
        
    def create_debug_section(self):
        """ Creates and returns a debug section in the HSL3 context. """
        debug_section = Hsl3DebugSection()
        return debug_section
    
    def run_in_context(self, callback, params):
        """
        Run a function in the HSL3 context.
        
        Calls a method in the context of the node. 
        This method is always necessary if data from an external thread is to be called and processed in the context of the node.
        
        Parameters:
         - callback - Method called in the context of the node.
         - params - Tuple transferred to the method called as a parameter.
        
        Exceptions:
         - If no method is transferred for the callback parameter, an exception of the ValueError type is triggered.
         - If no tuple is transferred for the params parameter, an exception of the ValueError type is triggered.
        """
        print(f"\nRunning in context: {callback.__name__} with params: {params}")
        callback(*params)
    
    def set_output(self, index_or_key: Union[str, int], value: Union[float, int, bytes]):
        """Set an output value in the HSL3 context.

        Sets the specified output to the transferred value. May only be called in the context of the node. If the method is called in a different context/thread, an exception is triggered.
        
        Parameters:
         - index_or_key - Index or key of the input. If the index or key does not exist, an exception is triggered.
         - value - Value to be written to the input. Multiple calls in succession overwrite the previous value. Only one value is sent to the output.
        
        Important: The parameter must be of the type float, int or bytes. The HS/FS firmware only supports strings of the type "bytes" within the processing of the logic. De-/encoding may have to be performed by the node itself.
        
        Exceptions:
         - If the method is not called from the thread of the context, an exception of type Hsl3ContextError is triggered.
         - If, for the value parameter, None or a "string" type value is transferred, an exception  of the ValueError type is triggered.        
        """
       
        if not index_or_key in self.outputs.keys():
            raise ValueError(f"Output index or key '{index_or_key}' does not exist.") 
        
        self.outputs.get(index_or_key).value = value

        if isinstance(value, str):
            print(f"ERROR: String values are not allowed. Encode to bytes before setting the output. Key: {index_or_key}, Value: {value}")
            exit()
        elif isinstance(value, (bytes, bytearray)):
            display = value.decode("ascii")
        else:
            display=value
        
        #print(f"Output set: {index_or_key} = {display}")
    
    def set_store(self, index_or_key: Union[str, int], value: Union[float, int, bytes]):
        """Set a store value in the HSL3 context.
        Sets the specified memory variable to the transferred value. May only be called in the context of the node.
        
        Parameters:
         - index_or_key - Index or key of the memory variable. If the index or key does not exist, an exception is triggered.
         - value - Value to be written to the memory variable. Must be of the type float, int or bytes, otherwise an exception is triggered.
        
        Important: The parameter must be of the type float, int or bytes. The HS/FS firmware only supports strings of the type "bytes" within the processing of the logic. De-/encoding may have to be performed by the node itself.
        Exceptions:
        
         - If the method is not called from the thread of the context, an exception of type Hsl3ContextError is triggered.
         - If, for the value parameter, None or a "string" type value is transferred, an exception of the ValueError type is triggered.
        """
        if not isinstance(value, (float, int, bytes)):
            raise ValueError("Store values must be float, int or bytes.")
        store_key = index_or_key.upper() if isinstance(index_or_key, str) else index_or_key
        if store_key not in self.stores.keys():
            raise ValueError(f"Store index or key '{index_or_key}' does not exist.")
        try:
            store = self.stores.get(store_key)
        except KeyError as exc:
            raise ValueError(f"Store index or key '{index_or_key}' does not exist.") from exc
        store.value = value
        store._changed = False
        self.save_store_values()

    def save_store_values(self):
        """Persist the current store values to ``logic-node-stores.json`` in the working directory.

        This file-backed persistence supports the local framework/test runtime;
        HomeServer HSL stores are marked remanent by the module generator.
        """
        store_keys = list(self.stores.keys())
        named_keys_by_slot = {
            id(self.stores.get(key)): key
            for key in store_keys
            if isinstance(key, str)
        }
        stores_list = []
        for index in sorted(key for key in store_keys if isinstance(key, int)):
            store = self.stores.get(index)
            value = store.value
            if isinstance(value, (bytes, bytearray)):
                value = bytes(value).decode("ascii")
            elif isinstance(value, (int, float)):
                value = str(value)
            else:
                raise ValueError(f"Unsupported store value type for index {index}: {type(value).__name__}.")
            stores_list.append({
                "key": named_keys_by_slot.get(id(store), index),
                "value": value,
            })

        with open(STORE_VALUES_FILE, "w", encoding="utf-8") as outfile:
            json.dump(stores_list, outfile, indent=4)

    def load_store_values(self):
        """Restore saved store values from ``logic-node-stores.json`` before node initialization.

        String stores are restored as ASCII bytes, while numeric stores are
        reconstructed using the saved value and configured slot type.
        """
        try:
            with open(STORE_VALUES_FILE, "r", encoding="utf-8") as infile:
                if infile.read().strip() == "":
                    return
                infile.seek(0)
                stores_list = json.load(infile)
        except FileNotFoundError:
            return

        if not isinstance(stores_list, list):
            raise ValueError("Store values file must contain a JSON list.")

        for item in stores_list:
            if not isinstance(item, dict) or "key" not in item or "value" not in item:
                raise ValueError("Each saved store entry must contain 'key' and 'value'.")

            key = item["key"]
            if not isinstance(key, (str, int)) or isinstance(key, bool):
                raise ValueError(f"Invalid store key in {STORE_VALUES_FILE}: {key!r}.")
            try:
                store = self.stores.get(key)
            except KeyError:
                print(f"Store key '{key}' from saved values file not found in current config, skipping.")
                continue

            value = item["value"]
            if not isinstance(value, str):
                raise ValueError(f"Saved value for store '{key}' must be text.")
            current_value = store.value
            if isinstance(current_value, (bytes, bytearray)):
                restored_value = value.encode("ascii")
            elif isinstance(current_value, int) and "." not in value and "e" not in value.lower():
                restored_value = int(value)
            else:
                restored_value = float(value)

            store.value = restored_value
            store._changed = False


    def set_timer(self, index_or_key: Union[str, int], seconds: Union[int, None]):
        """Set a timer in the HSL3 context.
        Sets a timer with the specified index or key to the transferred time. May only be called in the context of the node.
        
        Parameters:
         - index_or_key - Index or key of the timer. If the index or key does not exist, an exception is triggered.
         - seconds - Value in seconds after which the timer is triggered. If the value None or 0 is transferred, the timer is stopped. If an invalid value is transferred, an exception is triggered.
        
        Exceptions:
         - If the method is not called from the thread of the context, an exception of type Hsl3ContextError is triggered.
        """
        
        def timer_thread():
            print(f"Starting timer thread for: {index_or_key} with {seconds} seconds")
            self.active_timers[str(index_or_key)] = threading.Timer(seconds if seconds is not None else 0, self.hs_timer_callback, args=(index_or_key,))
            self.active_timers[str(index_or_key)].start()
            self.timers.get(index_or_key).value = seconds
            self.timers.get(index_or_key)._changed = False

        if index_or_key not in self.timers.keys():
            raise ValueError(f"Timer with index or key '{index_or_key}' does not exist.")

        if seconds is not None and seconds < 0:
            raise ValueError(f"Invalid timer value: {seconds}")

        if seconds is None or seconds == 0:
            self.hs_timer_callback(index_or_key, True)
            return

        active_timer = self.active_timers.get(str(index_or_key))
        if active_timer:
            print(f"Cancelling timer thread for: {index_or_key}")
            active_timer.cancel()

        if seconds is not None and seconds > 0:
            timer_thread()
        # print(f"Timer set: {index_or_key} = {seconds} seconds")
    
    def hs_timer_callback(self, index_or_key, stop=False):
        """Stop a timer in the HSL3 context.
        Is called when a timer with the specified index or key expires. Then triggers the node callback if it is set.
        
        Parameters:
         - index_or_key - Index or key of the timer. If the index or key does not exist, an exception is triggered.
        
        Exceptions:
         - If the method is not called from the thread of the context, an exception of type Hsl3ContextError is triggered.
        """
        if index_or_key in self.timers.keys():
            if index_or_key in self.active_timers.keys():
                active_timer = self.active_timers.get(index_or_key)
                if active_timer:
                    print(f"Cancelling timer thread for: {index_or_key}")
                    active_timer.cancel()
                del self.active_timers[str(index_or_key)]

            self.timers.get(index_or_key).value =0
            
            if self.timer_callback and not stop:
                self.timer_callback(self.timers)
        else:
            raise ValueError(f"Timer with index or key '{index_or_key}' does not exist.")

    def get_logger(self, host="127.0.0.1", port=65002, console=False, level=logging.INFO):
        """Generates a logger with which log messages can be sent via Syslog. The HS-specific Syslog server can be reached at the address 127.0.0.1:65002.
        
        Parameters:
         - host - Hostname or IP address of the Syslog server.
         - port - Port number of the Syslog server.
         - console - Boolean indicating whether to also log to the console.
         - level - Logging level.
        """
        return Hsl3Logger(self.name, host, port, console, level)

    def get_instance(self, instance_id):         
        """ Returns the instance of an HSL3 node. Parameters:
         - instance_id - ID of an HSL3 node. The instance must belong to the same context. 
        """
        pass

    def get_context_id(self):

        """ Returns the ID of the current context (string). """
        pass
    
    def get_instance_id(self):
        """ Returns the ID of the current instance (Int). """
        pass
    
    def get_module_id(self):
        """ Returns the ID of the current module (Int). """
        return self.config.id if self.config else None
