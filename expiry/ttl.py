# expiry/ttl.py
import time

class ExpiryManager:
    def __init__(self, db):
        self.db = db
        self.ttl_map = {} # Key -> Absolute Unix Expiry Timestamp

    def set_ttl(self, key: str, seconds: int):
        self.ttl_map[key] = time.time() + seconds

    def clear_ttl(self, key: str):
        self.ttl_map.pop(key, None)

    def is_expired(self, key: str) -> bool:
        if key in self.ttl_map:
            if time.time() > self.ttl_map[key]:
                return True
        return False

    def run_loop(self):
        """Active background active-eviction sweeper loop."""
        while True:
            time.sleep(1) # Frequency scale checkpoint
            now = time.time()
            expired_keys = [k for k, timestamp in self.ttl_map.items() if now > timestamp]
            
            for key in expired_keys:
                with self.db.lock:
                    self.db.strings.pop(key, None)
                    self.db.lists.pop(key, None)
                    self.db.sets.pop(key, None)
                    self.db.hashes.pop(key, None)
                    self.ttl_map.pop(key, None)