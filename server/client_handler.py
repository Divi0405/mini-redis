# client.py
import socket
import sys

def run_cli():
    print("Mini-Redis CLI Client Ready.")
    
    # 1. Do an initial handshake check to ensure the server is alive
    try:
        test_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        test_client.connect(('127.0.0.1', 6379))
        test_client.close()
    except Exception:
        print("\n[CRITICAL ERROR] Could not connect to Mini-Redis server at 127.0.0.1:6379.")
        print("-> Make sure you ran 'python main.py' in a separate terminal window first!\n")
        return

    print("Connected to server. Type exit to quit.\n")
    
    while True:
        try:
            cmd_input = input("mini-redis> ").strip()
            if not cmd_input:
                continue
            if cmd_input.lower() in ["exit", "quit"]:
                break
                
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.connect(('127.0.0.1', 6379))
            
            tokens = cmd_input.split()
            resp_payload = f"*{len(tokens)}\r\n"
            for token in tokens:
                resp_payload += f"${len(token)}\r\n{token}\r\n"
                
            client.sendall(resp_payload.encode('utf-8'))
            response = client.recv(4096).decode('utf-8')
            
            print(response.replace('\r\n', '\n').strip())
            client.close()
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"(error) Connection broken: {e}")
            break

if __name__ == "__main__":
    run_cli()