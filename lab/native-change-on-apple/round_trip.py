"""Exit 0 when a datagram from each source reaches SERVER and its answer comes back from SERVER.
docs/transport/evidence/native-change-on-apple.md §2"""
import socket
import sys

server, sources = sys.argv[1], sys.argv[2:]
listener = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
listener.bind((server, 0))
listener.settimeout(2)
ok = True
for source in sources:
    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.bind((source, 0))
    client.settimeout(2)
    client.sendto(b"ask", listener.getsockname())
    try:
        _, peer = listener.recvfrom(16)
        listener.sendto(b"answer", peer)
        _, back = client.recvfrom(16)
        print(f"{source}: there from {peer[0]}, back from {back[0]}")
        ok &= back[0] == server
    except socket.timeout:
        print(f"{source}: no answer")
        ok = False
sys.exit(0 if ok else 1)
