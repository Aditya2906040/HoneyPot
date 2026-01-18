import socket
import time
import json
import uuid

HOST = "0.0.0.0"
PORT = 2222
BUF_SIZE = 4096

TEXT_LOG = "ssh_text.log"
JSON_LOG = "ssh_events.jsonl"

# --- Socket setup ---
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind((HOST, PORT))
s.listen(1)

print(f"Listening on port {PORT}")

conn, addr = s.accept()
print("Connection from", addr)

# --- Logs ---
text_log = open(TEXT_LOG, "a")
json_log = open(JSON_LOG, "a")

def log_text(line):
    print(line)
    text_log.write(line + "\n")
    text_log.flush()

def log_json(obj):
    json_log.write(json.dumps(obj) + "\n")
    json_log.flush()

def ascii_payload(data):
    return "".join(chr(b) if 32 <= b <= 126 else "." for b in data)

# --- Session ---
session_id = str(uuid.uuid4())
start_time = time.time()
last_time = start_time

# --- Send fake SSH banner ---
banner = b"SSH-2.0-OpenSSH_7.4p1\r\n"
conn.sendall(banner)

log_text("Sent SSH banner")
log_json({
    "event": "banner_sent",
    "session_id": session_id,
    "banner": banner.decode().strip()
})

# --- Connection event ---
log_text(f"Connection start from {addr}")
log_json({
    "event": "connect",
    "session_id": session_id,
    "src_ip": addr[0],
    "src_port": addr[1],
    "dst_port": PORT,
    "timestamp": start_time
})

# --- Receive loop ---
while True:
    data = conn.recv(BUF_SIZE)
    now = time.time()

    if not data:
        log_text("Client closed connection")
        log_json({
            "event": "close",
            "session_id": session_id,
            "timestamp": now,
            "duration_sec": round(now - start_time, 3)
        })
        break

    delta = now - last_time
    last_time = now

    ascii_data = ascii_payload(data)

    log_text("-----")
    log_text(f"Bytes received: {len(data)}")
    log_text(f"Delta since last packet: {round(delta, 3)} sec")
    log_text(f"ASCII: {ascii_data}")

    log_json({
        "event": "recv",
        "session_id": session_id,
        "timestamp": now,
        "delta_sec": round(delta, 3),
        "bytes": len(data),
        "payload_ascii": ascii_data
    })

# --- Cleanup ---
conn.close()
text_log.close()
json_log.close()
s.close()

print("Session duration:", round(time.time() - start_time, 3), "sec")
