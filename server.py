import socket, sys
host = sys.argv[1] if len(sys.argv) > 1 else "0.0.0.0"
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind((host, 9000)); s.listen()
print(f"Listening on {host}:9000")
while True:
    conn, (cip, cport) = s.accept()
    with conn:
        own_ip = conn.getsockname()[0]
        kind = "LOCAL" if cip == "127.0.0.1" or cip == own_ip else "REMOTE"
        print(f"Client {cip}:{cport} -> {kind}")
        msg = conn.recv(1024).decode()
        print("Message:", msg)
        conn.sendall(kind.encode())