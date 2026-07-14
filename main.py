# main.py
import asyncio
import sys
import threading
from core.database import Database
from server.server import RedisServer

async def main():
    db = Database()
    
    # 1. Load data from disk if previous instances left artifacts
    db.persistence.load_snapshot()
    db.persistence.replay_aof()
    
    # 2. Spin up the background TTL engine
    expiry_thread = threading.Thread(target=db.expiry_manager.run_loop, daemon=True)
    expiry_thread.start()
    
    # 3. Initialize the Core Async Network Listener
    server = RedisServer(db=db)
    await server.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[System] Graceful shutdown executed.")
        sys.exit(0)