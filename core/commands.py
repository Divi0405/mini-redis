# core/commands.py
from collections import deque
from core.database import Database
from core.parser import RESPParser
import time

def execute_command(tokens: list, db: Database) -> bytes:
    if not tokens:
        return b"-ERR empty command\r\n"
        
    cmd = tokens[0].upper()
    
    # --- INFRASTRUCTURE COMMANDS ---
    if cmd == "PING":
        return RESPParser.serialize_simple_string("PONG")

    # --- PHASE 1 & 2: STRINGS ---
    elif cmd == "SET":
        if len(tokens) < 3: return b"-ERR wrong number of arguments for 'set' command\r\n"
        key, val = tokens[1], tokens[2]
        with db.lock:
            db.strings[key] = val
            db.expiry_manager.clear_ttl(key)
        db.aof.append(f"SET {key} {val}")
        return b"+OK\r\n"
        
    elif cmd == "GET":
        if len(tokens) < 2: return b"-ERR wrong number of arguments for 'get' command\r\n"
        key = tokens[1]
        if not db.check_ttl(key) or key not in db.strings:
            return RESPParser.serialize_bulk(None)
        return RESPParser.serialize_bulk(db.strings[key])
        
    elif cmd == "DEL":
        if len(tokens) < 2: return b"-ERR wrong number of arguments for 'del' command\r\n"
        key = tokens[1]
        count = 0
        with db.lock:
            if key in db.strings or key in db.lists or key in db.sets or key in db.hashes:
                db.strings.pop(key, None)
                db.lists.pop(key, None)
                db.sets.pop(key, None)
                db.hashes.pop(key, None)
                db.expiry_manager.clear_ttl(key)
                count = 1
        if count > 0: db.aof.append(f"DEL {key}")
        return RESPParser.serialize_integer(count)

    elif cmd == "EXISTS":
        key = tokens[1]
        status = 1 if (db.check_ttl(key) and (key in db.strings or key in db.lists or key in db.sets or key in db.hashes)) else 0
        return RESPParser.serialize_integer(status)

    elif cmd in ["INCR", "DECR"]:
        key = tokens[1]
        with db.lock:
            current = int(db.strings.get(key, 0))
            current = current + 1 if cmd == "INCR" else current - 1
            db.strings[key] = str(current)
        db.aof.append(f"{cmd} {key}")
        return RESPParser.serialize_integer(current)

    elif cmd == "STRLEN":
        key = tokens[1]
        length = len(db.strings.get(key, "")) if db.check_ttl(key) else 0
        return RESPParser.serialize_integer(length)

    # --- PHASE 3: LISTS ---
    elif cmd in ["LPUSH", "RPUSH"]:
        key, val = tokens[1], tokens[2]
        with db.lock:
            if key not in db.lists: db.lists[key] = deque()
            db.lists[key].appendleft(val) if cmd == "LPUSH" else db.lists[key].append(val)
        db.aof.append(f"{cmd} {key} {val}")
        return RESPParser.serialize_integer(len(db.lists[key]))

    elif cmd in ["LPOP", "RPOP"]:
        key = tokens[1]
        if not db.check_ttl(key) or key not in db.lists or not db.lists[key]:
            return RESPParser.serialize_bulk(None)
        with db.lock:
            val = db.lists[key].popleft() if cmd == "LPOP" else db.lists[key].pop()
        db.aof.append(f"{cmd} {key}")
        return RESPParser.serialize_bulk(val)

    elif cmd == "LRANGE":
        key, start, stop = tokens[1], int(tokens[2]), int(tokens[3])
        if not db.check_ttl(key) or key not in db.lists: return b"*0\r\n"
        lst = list(db.lists[key])
        # Handle negative bounds conversion
        if start < 0: start = len(lst) + start
        if stop < 0: stop = len(lst) + stop
        sub_list = lst[start:stop + 1]
        return RESPParser.serialize_array(sub_list)

    # --- PHASE 4: SETS ---
    elif cmd == "SADD":
        key, member = tokens[1], tokens[2]
        with db.lock:
            if key not in db.sets: db.sets[key] = set()
            added = 1 if member not in db.sets[key] else 0
            db.sets[key].add(member)
        if added: db.aof.append(f"SADD {key} {member}")
        return RESPParser.serialize_integer(added)

    elif cmd == "SMEMBERS":
        key = tokens[1]
        if not db.check_ttl(key) or key not in db.sets: return b"*0\r\n"
        return RESPParser.serialize_array(list(db.sets[key]))

    # --- PHASE 5: HASHES ---
    elif cmd == "HSET":
        key, field, val = tokens[1], tokens[2], tokens[3]
        with db.lock:
            if key not in db.hashes: db.hashes[key] = {}
            db.hashes[key][field] = val
        db.aof.append(f"HSET {key} {field} {val}")
        return RESPParser.serialize_integer(1)

    elif cmd == "HGET":
        key, field = tokens[1], tokens[2]
        if not db.check_ttl(key) or key not in db.hashes or field not in db.hashes[key]:
            return RESPParser.serialize_bulk(None)
        return RESPParser.serialize_bulk(db.hashes[key][field])

    # --- PHASE 6: TTL EXPIRY ---
    elif cmd == "EXPIRE":
        key, seconds = tokens[1], int(tokens[2])
        with db.lock:
            db.expiry_manager.set_ttl(key, seconds)
        return RESPParser.serialize_integer(1)

    return f"-ERR unknown command '{cmd}'\r\n".encode('utf-8')