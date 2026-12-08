
import socket

HOST = "0.0.0.0"
PORT = 9000

srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

srv.bind((HOST, PORT))
srv.listen()

print(f"Server listening on {HOST}:{PORT}")

while True:
    conn, addr = srv.accept()

    client_ip, client_port = addr

    print(f"Client connected: IP={client_ip} port={client_port}")

    origin = "LOCAL" if client_ip in ("127.0.0.1", "::1") else "REMOTE"

    data = conn.recv(1024)

    if data:
        print("Received:", data.decode())
        conn.sendall(origin.encode())

    conn.close()
