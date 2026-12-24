"""The slow-link test alone; /proc/net/udp polled each millisecond: the most drops each UDP socket reached, by role."""
import os, subprocess, sys, time
def hexaddr(a):
    ip, port = a.split(":"); ip = ".".join(str(int(ip[i:i+2], 16)) for i in (6, 4, 2, 0)); return f"{ip}:{int(port, 16)}"
def table():
    out = {}
    for l in open("/proc/net/udp").read().splitlines()[1:]:
        c = l.split(); out[c[9]] = (hexaddr(c[1]), hexaddr(c[2]), int(c[12]))
    return out
def rcvbuf():
    lines = [l.split() for l in open("/proc/net/snmp") if l.startswith("Udp:")]
    return int(lines[1][lines[0].index("RcvbufErrors")])
def why_failed(out):
    """Each panic's place and its next line, joined."""
    lines = out.splitlines()
    return "; ".join(f"{l.split(' panicked at ')[1]} {lines[i + 1].strip()}" for i, l in enumerate(lines) if " panicked at " in l and i + 1 < len(lines)) or "-"
def once(lab, target):
    seen, before = {}, rcvbuf()
    p = subprocess.Popen(["cargo", "test", "-p", "switch-client", "--quiet", "--", "--exact", "run::tests::a_frame_slower_than_the_silence_is_no_change"],
                         cwd=lab, env={**os.environ, "CARGO_TARGET_DIR": target}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    while p.poll() is None:
        for inode, (local, remote, drops) in table().items():
            prev = seen.get(inode, (local, remote, 0))
            seen[inode] = (local, remote, max(prev[2], drops))
        time.sleep(0.001)
    why = why_failed(p.stdout.read())
    far = [v for v in seen.values() if v[1] != "0.0.0.0:0" and v[0].startswith("127.")]
    server_ports = {v[1] for v in far}
    def role(v):
        if v[1] != "0.0.0.0:0": return "relay_far"
        if v[0] in server_ports: return "server"
        if v[0].startswith("0.0.0.0"): return "client"
        return "relay_near_or_other"
    by = {}
    for v in seen.values():
        by[role(v)] = by.get(role(v), 0) + v[2]
    return p.returncode == 0, rcvbuf() - before, by, why
if __name__ == "__main__":
    print(once(sys.argv[1], sys.argv[2]))
