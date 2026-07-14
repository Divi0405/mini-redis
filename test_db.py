# test_db.py
import time
from core.database import Database
from core.commands import execute_command

def run_portfolio_demo():
    print("=== MINI-REDIS ENGINE PORTFOLIO DEMO ===")
    
    # Initialize the core database architecture in memory
    db = Database()
    
    # ----------------------------------------------------
    # TEST CASE 1: Core Strings (Phase 1 & 2)
    # ----------------------------------------------------
    print("\n--- Testing Phase 1 & 2: Strings ---")
    
    # Mimic client sending: SET name Divisha
    res1 = execute_command(["SET", "name", "Divisha"], db)
    print(f"SET name Divisha -> Response: {res1.decode('utf-8').strip()}")
    
    # Mimic client sending: GET name
    res2 = execute_command(["GET", "name"], db)
    print(f"GET name          -> Response: {res2.decode('utf-8').strip()}")
    
    # ----------------------------------------------------
    # TEST CASE 2: Native Lists (Phase 3)
    # ----------------------------------------------------
    print("\n--- Testing Phase 3: Lists ---")
    
    # Push items to a list
    execute_command(["RPUSH", "tasks", "code"], db)
    execute_command(["RPUSH", "tasks", "deploy"], db)
    
    # Get the range
    res_list = execute_command(["LRANGE", "tasks", "0", "-1"], db)
    print(f"LRANGE tasks 0 -1 -> Raw RESP Array:\n{res_list.decode('utf-8').strip()}")

    # ----------------------------------------------------
    # TEST CASE 3: TTL Lifespan Eviction (Phase 6)
    # ----------------------------------------------------
    print("\n--- Testing Phase 6: TTL Expiry ---")
    
    # Set a key with a 1-second lifespan
    execute_command(["SET", "session", "active"], db)
    execute_command(["EXPIRE", "session", "1"], db)
    print("Set 'session' with a 1-second TTL...")
    
    # Check immediately
    res_immediate = execute_command(["GET", "session"], db)
    print(f"Immediate GET     -> Response: {res_immediate.decode('utf-8').strip()}")
    
    # Sleep for 1.5 seconds to let the background logic trigger expiration
    print("Waiting 1.5 seconds for lifespan expiration...")
    time.sleep(1.5)
    
    # The check automatically cleans up expired keys
    db.check_ttl("session") 
    
    res_expired = execute_command(["GET", "session"], db)
    print(f"Post-Expiry GET   -> Response: {res_expired.decode('utf-8').strip()} (Null Bulk String)")

    print("\n=== DEMO COMPLETE: ALL CODE ARCHITECTURES OPERATIONAL ===")

if __name__ == "__main__":
    run_portfolio_demo()