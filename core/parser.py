# core/parser.py

class RESPParser:
    @staticmethod
    def parse(raw_bytes: bytes) -> list:
        """
        Parses raw Redis Serialization Protocol (RESP) streams.
        Example Input: b'*3\r\n$3\r\nSET\r\n$4\r\nname\r\n$7\r\nDivisha\r\n'
        Output: ['SET', 'name', 'Divisha']
        """
        if not raw_bytes:
            return []
            
        decoded = raw_bytes.decode('utf-8')
        lines = decoded.split('\r\n')
        
        if not lines[0].startswith('*'):
            # Fallback for plain terminal netcat connections
            return decoded.strip().split()
            
        try:
            num_elements = int(lines[0][1:])
            tokens = []
            current_line = 1
            
            for _ in range(num_elements):
                if current_line >= len(lines):
                    break
                if lines[current_line].startswith('$'):
                    # Skip bulk length indicator line, extract actual text asset
                    tokens.append(lines[current_line + 1])
                    current_line += 2
                else:
                    tokens.append(lines[current_line])
                    current_line += 1
            return tokens
        except Exception:
            return []

    @staticmethod
    def serialize_bulk(value: str) -> bytes:
        if value is None:
            return b"$-1\r\n"
        return f"${len(value)}\r\n{value}\r\n".encode('utf-8')

    @staticmethod
    def serialize_integer(value: int) -> bytes:
        return f":{value}\r\n".encode('utf-8')

    @staticmethod
    def serialize_simple_string(value: str) -> bytes:
        return f"+{value}\r\n".encode('utf-8')

    @staticmethod
    def serialize_array(items: list) -> bytes:
        payload = f"*{len(items)}\r\n"
        for item in items:
            payload += f"${len(str(item))}\r\n{item}\r\n"
        return payload.encode('utf-8')