import socket
import time

HOST = "0.0.0.0"
PORT = 2222
BUF_SIZE = 4096
LOG_FILE = "./ssh_text.log"

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((HOST, PORT))
s.listen(1)

print("Listening on port", PORT)

conn, addr = s.accept()
print("Connection from", addr)

log = open(LOG_FILE, "a")

def log_line(line):
    print(line)
    log.write(line + "\n")
    log.flush()

# send fake SSH banner
banner = b"SSH-2.0-OpenSSH_7.4p1\r\n"
conn.sendall(banner)
log_line("Sent banner")
log_line("".join(chr(b) if 32 <= b <= 126 else "." for b in banner))


start_time = time.time()
last_time = start_time

log_line(f"Connection start from {addr}")

while True:
    data = conn.recv(BUF_SIZE)
    now = time.time()

    if not data:
        log_line("Client closed connection")
        break

    delta = now - last_time
    last_time = now

    log_line("-----")
    log_line(f"Time since connection: {round(now - start_time, 3)} sec")
    log_line(f"Delta since last packet: {round(delta, 3)} sec")
    log_line(f"Bytes received: {len(data)}")
    log_line(f"HEX: {data.hex()}")
    log_line(
        "ASCII: " +
        "".join(chr(b) if 32 <= b <= 126 else "." for b in data)
    )

conn.close()
log.close()
s.close()

print("Session duration:", round(time.time() - start_time, 3), "sec")
