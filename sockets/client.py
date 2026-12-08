
import socket
import sys

if len(sys.argv) < 2:
    print("Usage: python3 client.py <server_ip>")
    sys.exit(1)

server_ip = sys.argv[1]
port = 9000

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

s.connect((server_ip, port))

s.sendall(b"hello")

reply = s.recv(1024).decode()

print("Reply:", reply)

s.close()
