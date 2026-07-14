# persistence/snapshot.py
import pickle
import os
import threading
import time
from core.parser import RESPParser

class SnapshotEngine:
    def __init__(self, db, filepath="dump.rdb"):
        self.db = db
        self.filepath = filepath
        # Track engine thread to initiate asynchronous runtime dump cycles
        threading.Thread(target=self._snapshot_cron, daemon=True).start()

    def save_snapshot(self):
        with self.db.lock:
            state = {
                "strings": self.db.strings,
                "lists": self.db.lists,
                "sets": self.db.sets,
                "hashes": self.db.hashes,
                "ttls": self.db.expiry_manager.ttl_map
            }
        with open(self.filepath, "wb") as f:
            pickle.dump(state, f)

    def load_snapshot(self):
        if not os.path.exists(self.filepath):
            return
        try:
            with open(self.filepath, "rb") as f:
                state = pickle.load(f)
                self.db.strings = state.get("strings", {})
                self.db.lists = state.get("lists", {})
                self.db.sets = state.get("sets", {})
                self.db.hashes = state.get("hashes", {})
                self.db.expiry_manager.ttl_map = state.get("ttls", {})
            print("[Storage] Point-in-Time binary backup snapshot loaded successfully.")
        except Exception:
            print("[Storage] Corrupt snapshot file ignored.")

    def replay_aof(self, aof_path="appendonly.aof"):
        if not os.path.exists(aof_path):
            return
        print("[Storage] Replaying transactional AOF ledger operations...")
        from core.commands import execute_command
        with open(aof_path, "r") as f:
            for line in f:
                tokens = line.strip().split()
                if tokens:
                    # Execute transactions back into in-memory structures without triggering cyclic AOF writes
                    execute_command(tokens, self.db)

    def _snapshot_cron(self):
        while True:
            time.sleep(60) # Snapshot Interval Frequency
            self.save_snapshot()