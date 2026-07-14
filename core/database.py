# core/database.py
import threading
from collections import deque
from expiry.ttl import ExpiryManager
from persistence.snapshot import SnapshotEngine
from persistence.append_log import AOFEngine

class Database:
    def __init__(self):
        # Master storage engines mapped by data structure schemas
        self.strings = {}     # Key -> String
        self.lists = {}       # Key -> Deque
        self.sets = {}        # Key -> Set
        self.hashes = {}      # Key -> Dict
        
        # Concurrency Lock protecting core dictionaries from data mutation race-conditions
        self.lock = threading.Lock()
        
        # Instantiate sub-system modules
        self.expiry_manager = ExpiryManager(self)
        self.persistence = SnapshotEngine(self)
        self.aof = AOFEngine()

    def check_ttl(self, key: str) -> bool:
        """Returns True if the key is active, False if expired and purged."""
        if self.expiry_manager.is_expired(key):
            with self.lock:
                self.strings.pop(key, None)
                self.lists.pop(key, None)
                self.sets.pop(key, None)
                self.hashes.pop(key, None)
            return False
        return True