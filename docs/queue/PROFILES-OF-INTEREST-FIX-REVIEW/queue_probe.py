# Temporary (PROFILES-OF-INTEREST-FIX-REVIEW). probe: n numbered datagrams of size bytes to 4433 at mbit Mbit/s (0: at once),
# in groups of 10; prints "<received> <max rtt ms> <median rtt ms of the last fifth received>".
import socket, statistics, sys, threading, time
n, size, mbit = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.77.0.1", 4433)); s.settimeout(1.5)
s.setsockopt(socket.SOL_SOCKET, 33, 8 << 20)
sent, rtt = [0.0] * n, {}
def read():
    try:
        while True:
            i = int.from_bytes(s.recv(2048)[:4], "big"); rtt[i] = (time.monotonic() - sent[i]) * 1000
    except socket.timeout:
        pass
reader = threading.Thread(target=read); reader.start()
group_s = 10 * size * 8 / (mbit * 1e6) if mbit else 0
t0 = time.monotonic()
for i in range(n):
    if mbit and i % 10 == 0:
        wait = t0 + (i // 10) * group_s - time.monotonic()
        if wait > 0:
            time.sleep(wait)
    sent[i] = time.monotonic(); s.send(i.to_bytes(4, "big") + b"x" * (size - 4))
took = time.monotonic() - t0
reader.join()
late = [rtt[i] for i in sorted(rtt)][-max(1, len(rtt) // 5):]
print(len(rtt), round(max(rtt.values()), 1) if rtt else 0, round(statistics.median(late), 1) if rtt else 0,
      "offered", round(n * size * 8 / took / 1e6, 1) if took else 0, "Mbit/s")
