# persistence/append_log.py
import os

class AOFEngine:
    def __init__(self, filepath="appendonly.aof"):
        self.filepath = filepath

    def append(self, command_string: str):
        """Appends safe text mutations out to sequential storage arrays."""
        with open(self.filepath, "a") as f:
            f.write(f"{command_string}\n")