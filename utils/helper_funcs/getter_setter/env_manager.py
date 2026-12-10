"""Getter and setter for environment variables in Databricks.

Note: values set here live only in the current Python session.
~/.bashrc (persist_bashrc=True) is only read by NEW terminal / bash sessions on
the same driver, and is lost when the cluster restarts.
"""
import os


class EnvManager:
    """Getter and Setter class to manage environment variables in Databricks."""

    def get_var(self, key: str, default: str = None) -> str:
        """Getter: Retrieves an environment variable."""
        return os.environ.get(key, default)

    def set_var(self, key: str, value: str, persist_bashrc: bool = False):
        """Setter: Sets an environment variable in the current session,
        and optionally writes it to ~/.bashrc for terminal sessions.
        """
        # 1. Set for the current Python/Spark driver session
        os.environ[key] = str(value)

        # 2. Optionally append to ~/.bashrc so bash/terminal commands can see it
        if persist_bashrc:
            bashrc_path = os.path.expanduser("~/.bashrc")
            export_line = f'export {key}="{value}"\n'

            # Read existing lines to avoid duplicates
            if os.path.exists(bashrc_path):
                with open(bashrc_path, "r") as f:
                    lines = f.readlines()
            else:
                lines = []

            # Update existing key or append new one
            updated = False
            with open(bashrc_path, "w") as f:
                for line in lines:
                    if line.startswith(f"export {key}="):
                        f.write(export_line)
                        updated = True
                    else:
                        f.write(line)
                if not updated:
                    f.write(export_line)
