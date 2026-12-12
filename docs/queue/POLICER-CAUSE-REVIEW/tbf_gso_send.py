"""Sends GSO batches and the same datagrams singly through a qdisc: `ip netns exec pa python3 -I tbf_gso_send.py TRIALS [SEG]`."""
import socket, time, sys
SEG = int(sys.argv[2]) if len(sys.argv) > 2 else 1200
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.9.0.2", 9000))
def payload(tag, n): return b"".join((tag + b"%04d" % i).ljust(SEG, b"x") for i in range(n))
trials = int(sys.argv[1]); arms = [("G24", 24, True), ("S24", 24, False), ("G2", 2, True), ("G3", 3, True)] if SEG == 1200 else [("L24", 24, True), ("T24", 24, False)]
for t in range(trials):
    for a, n, gso in (arms if t % 2 == 0 else arms[::-1]):
        tag = (a + "%03d" % t).encode()[:8].ljust(8, b"_")
        if gso:
            s.setsockopt(17, 103, SEG); s.send(payload(tag, n)[:n*SEG])
        else:
            s.setsockopt(17, 103, 0)
            for i in range(n): s.send(payload(tag, n)[i*SEG:(i+1)*SEG])
        time.sleep(0.2)
