import socket
import time

HOST = "0.0.0.0"
PORT = 2222
BUF_SIZE = 4096

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((HOST, PORT))
s.listen(1)

print("Listening on port 2222...")

conn, addr = s.accept()
print("Connection from", addr)

start = time.time()

while True:
    data = conn.recv(BUF_SIZE)
    if not data:
        print("Client closed connection")
        break

    print("Received", len(data), "bytes")
    print("RAW:", data)
    print("HEX:", data.hex())
    print("ASCII:", "".join(chr(b) if 32 <= b <= 126 else "." for b in data))
    print("-" * 40)

conn.close()
s.close()

print("Session duration:", time.time() - start, "seconds")
