import socket
import time

HOST = "0.0.0.0"
PORT = 2222
BUF_SIZE = 4096

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((HOST, PORT))
s.listen(1)

print("Listening on port", PORT)

conn, addr = s.accept()
print("Connection from", addr)

# v2 banner
banner = b"SSH-2.0-OpenSSH_7.4p1\r\n"
conn.sendall(banner)
print("Sent banner")

start_time = time.time()
last_time = start_time

while True:
    data = conn.recv(BUF_SIZE)
    now = time.time()

    if not data:
        print("Client closed connection")
        break

    delta = now - last_time
    last_time = now

    print("-----")
    print("Time since connection:", round(now - start_time, 3), "sec")
    print("Delta since last packet:", round(delta, 3), "sec")
    print("Bytes received:", len(data))
    print("HEX:", data.hex())
    print("ASCII:", "".join(chr(b) if 32 <= b <= 126 else "." for b in data))

conn.close()
s.close()

print("Session duration:", round(time.time() - start_time, 3), "sec")
