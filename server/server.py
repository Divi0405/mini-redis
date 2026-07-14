# server/server.py
import asyncio
from core.parser import RESPParser
from core.commands import execute_command

class RedisServer:
    def __init__(self, host='127.0.0.1', port=6379, db=None):
        self.host = host
        self.port = port
        self.db = db

    async def start(self):
        # Initialize highly performant async stream connection daemon
        server = await asyncio.start_server(self.handle_connection, self.host, self.port)
        print(f"[Network] Engine operational on TCP connection {self.host}:{self.port}")
        async with server:
            await server.serve_forever()

    async def handle_connection(self, reader, writer):
        while True:
            try:
                data = await reader.read(1024)
                if not data:
                    break
                    
                # Process structural tokens through engine
                tokens = RESPParser.parse(data)
                response = execute_command(tokens, self.db)
                
                writer.write(response)
                await writer.drain()
            except Exception:
                break
        writer.close()
        await writer.wait_closed()