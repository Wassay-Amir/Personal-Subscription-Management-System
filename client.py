import socket, sys
ip = sys.argv[1]; msg = sys.argv[2] if len(sys.argv) > 2 else "hello"
try:
    c = socket.create_connection((ip, 9000), timeout=5)
    c.sendall(msg.encode()); print("Reply:", c.recv(1024).decode()); c.close()
except OSError as e:
    print("Connection failed:", e)