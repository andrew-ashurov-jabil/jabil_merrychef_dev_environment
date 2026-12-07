#!/usr/bin/env python3
# Usage: io.py <input|holding> <addr>=<value> ...  Writes emulator IO registers over its REST port.
import json, socket, sys
table, pairs = sys.argv[1], dict(a.split("=") for a in sys.argv[2:])
body = json.dumps({"command": "write", "table": table, "values": {k: int(v) for k, v in pairs.items()}})
req = f"POST / HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n{body}"
s = socket.create_connection(("127.0.0.1", 8080), timeout=5)
s.sendall(req.encode())
print(s.recv(4096).decode(errors="replace"))
