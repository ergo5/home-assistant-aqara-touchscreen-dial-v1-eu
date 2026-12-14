#!/usr/bin/env python3
"""Stand-in Aqara property service, for capturing client frames.

Binds an abstract Unix socket named `property_service` — the transport the
extracted `agetprop`/`asetprop` clients use — prints every received frame as text
and hex, and answers with a canned reply so the client continues to its read
path. Run it inside the same namespace as `qemu-arm-static`; abstract sockets are
scoped to the network namespace.

Read-only with respect to any device: it only serves local clients.

Usage:
    python3 mock_prop.py ["ACK ro.sys.fw_ver 1.2.4_0018"] [seconds]
"""
import binascii
import socket
import sys
import threading
import time

REPLY = sys.argv[1] if len(sys.argv) > 1 else "ACK ro.sys.fw_ver 1.2.4_0018"
SECONDS = float(sys.argv[2]) if len(sys.argv) > 2 else 6.0
START = time.time()


def serve(sock: socket.socket, label: str) -> None:
    sock.listen(4)
    while time.time() - START < SECONDS:
        sock.settimeout(max(0.5, SECONDS - (time.time() - START)))
        try:
            conn, _ = sock.accept()
        except OSError:
            return
        print(f"[{label}] accepted", flush=True)
        conn.settimeout(2.0)
        try:
            while True:
                data = conn.recv(4096)
                if not data:
                    break
                print(f"[{label}] recv {len(data)}B text={data!r}", flush=True)
                print(f"[{label}] recv hex={binascii.hexlify(data).decode()}", flush=True)
                conn.sendall(REPLY.encode() + b"\0")
                print(f"[{label}] sent reply", flush=True)
        except OSError as exc:
            print(f"[{label}] {exc}", flush=True)
        finally:
            conn.close()


threads = []
abstract = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
abstract.bind(b"\0property_service")
threads.append(threading.Thread(target=serve, args=(abstract, "abstract"), daemon=True))

for t in threads:
    t.start()
time.sleep(SECONDS)
print("[done]", flush=True)
