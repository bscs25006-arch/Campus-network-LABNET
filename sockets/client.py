import socket
import sys

server_ip = sys.argv[1]
port = 9000

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((server_ip, port))
s.sendall(b"hello")
print("Reply:", s.recv(1024).decode())
s.close()