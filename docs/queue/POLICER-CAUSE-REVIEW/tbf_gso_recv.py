"""Counts datagrams by their 8-byte tag for N seconds: `ip netns exec pb python3 -I tbf_gso_recv.py N`."""
import socket, sys, time
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("10.9.0.2", 9000)); s.settimeout(0.05)
counts = {}
end = time.time() + float(sys.argv[1])
while time.time() < end:
    try: d, _ = s.recvfrom(2000)
    except socket.timeout: continue
    k = d[:8].decode(); counts[k] = counts.get(k, 0) + 1
import json; print(json.dumps(counts))
