"""Top-level package for the HSL3 tools and runtime stubs."""

__version__ = "0.3.0"

import os
import sys
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)