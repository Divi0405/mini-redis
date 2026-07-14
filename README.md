# Mini-Redis: Concurrent In-Memory Cache Engine

A production-grade, modular, in-memory key-value database engine built from scratch in Python, implementing the official **Redis Serialization Protocol (RESP)** specification.

## 🚀 Core Technical Features
* **Wire-Compatible Protocol Parser:** Hand-rolled stateful parser handling RESP Bulk Strings, Integers, Arrays, and Error structures natively.
* **Multi-Data-Structure Engine:** Engineered custom modular layers supporting String key-values, discrete doubly linked queues (`deques`), and associative hash metrics.
* **Deterministic Active Eviction:** Built a background daemon thread monitoring absolute Unix timestamp lifespans to automatically execute memory reclamation (TTL Expiry).
* **Durable Persistence Layers:** Structured point-in-time state serialization utilizing RDB snapshots (`pickle`) combined with log-structured transaction history capture (AOF mechanics).
* **High-Throughput Concurrency:** Utilizes non-blocking async execution handlers (`asyncio`) mapped to explicit mutex lock controls to prevent memory data race conditions.

## 💻 Architecture Setup
```text
mini-redis/
├── core/         # Core evaluation loop & database engine
├── server/       # TCP Socket server & network abstraction layer
├── persistence/  # Snapshot (RDB) & Append-Only File (AOF) writers
├── expiry/       # Active TTL background evictor daemon thread
├── main.py       # Async engine initialization entrypoint
└── test_db.py    # Autonomous validation suite

+---------------------------------------------------+
                  |                 ASYNC NETWORK LAYER               |
                  |  [client] ---> (asyncio TCP Server: Port 6379)    |
                  +-------------------------+-------------------------+
                                            |
                                   [Raw Network Bytes]
                                            v
                  +---------------------------------------------------+
                  |                 PROTOCOL PARSER                   |
                  |     (RESP Parser: Tokenizes Wire Format)          |
                  +-------------------------+-------------------------+
                                            |
                                     [Clean Tokens]
                                            v
                  +---------------------------------------------------+
                  |                COMMAND EXECUTOR                   |
                  |   (Routes to SET, GET, LPUSH, SADD, HSET, etc.)   |
                  +--------------------+----+----+--------------------+
                                       |    |    |
       +-------------------------------+    |    +------------------------------+
       | (Thread Lock Protection)           | (Appends Log)                     | (Triggers Engine)
       v                                    v                                   v
+-----------------------+        +--------------------+              +--------------------+
|  IN-MEMORY DATASTORE  |        |    AOF PERSISTENCE |              | LIFESPAN ENGINE    |
|  - dict (Strings/Hash)|        |  (appendonly.aof)  |              | (expiry/ttl.py)    |
|  - deque (Lists)      |        +--------------------+              +---------+----------+
|  - set (Sets)         |                                                      |
+----------+------------+        +--------------------+                        | (Active Eviction)
           |                     |    RDB SNAPSHOTS   | <----------------------+
           +-------------------> |     (dump.rdb)     | 
             (Periodic Pickle)   +--------------------+