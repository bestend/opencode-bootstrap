__version__ = "0.1.0"

from opencode_bootstrap.config import Config, get_config
from opencode_bootstrap.wizard import run_wizard

__all__ = ["Config", "get_config", "run_wizard", "__version__"]
