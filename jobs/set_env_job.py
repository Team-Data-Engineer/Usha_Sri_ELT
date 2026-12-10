"""OPTIONAL: copies config/.env into environment variables with EnvManager.
PERSIST_BASHRC = True also writes them to ~/.bashrc (terminal use only).
Passwords and keys are never written to ~/.bashrc.
Not needed for the pipeline: settings.py already reads config/.env.
"""
import os
import sys

try:
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    PROJECT_ROOT = os.path.dirname(os.getcwd())
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from utils.helper_funcs.getter_setter.env_manager import EnvManager
from utils.helper_funcs.getter_setter.settings import read_env_file

PERSIST_BASHRC = False
SENSITIVE_WORDS = ("PASSWORD", "SECRET", "ACCESS_KEY", "USER")

if __name__ == "__main__":
    env = EnvManager()
    values = read_env_file(os.path.join(PROJECT_ROOT, "config", ".env"))
    for key, value in values.items():
        is_sensitive = any(word in key for word in SENSITIVE_WORDS)
        env.set_var(key, value, persist_bashrc=PERSIST_BASHRC and not is_sensitive)
