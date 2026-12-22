#!/usr/bin/env python3
"""Host networking against rootless publish through pasta, a client in its own network namespace, the tap's
drops counted: docs/transport/evidence/rootless-publish.md. One JSON row a load on stdout.

    run.py IMAGE STUDIES SERIES COLD_FILL    after setup.sh; reads ask.json beside it
"""
import json, os, re, subprocess, sys, time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from order import order  # noqa: E402

SERVER_ADDR = "10.9.0.1"
HOST_VETH = "vh"
LINKS = {"open": None, "wifi": "delay 10ms rate 218mbit limit 2000"}  # the evidence page, §Links
ARMS = [("host", "bbr"), ("host", "cubic-restart"), ("rootless", "bbr"), ("rootless", "cubic-restart")]
CONTAINER = "network-mode-server"


def sh(*args, check=True):
    return subprocess.run(args, capture_output=True, text=True, check=check).stdout


def start(image, studies, series, arm, congestion):
    sh("podman", "rm", "-f", CONTAINER, check=False)
    net = ["--network", "host"] if arm == "host" else ["--network", "pasta", "-p", f"{SERVER_ADDR}:4433:4433/udp"]
    bind = ["--bind", SERVER_ADDR] if arm == "host" else []
    sh("podman", "run", "-d", "--name", CONTAINER, *net, *os.environ.get("RUN_FLAGS", "").split(),
       "-v", f"{studies}:/studies:ro", "-e", f"SERIES={series}", "-e", f"WT_URL=https://{SERVER_ADDR}:4433/",
       image, *bind, "--congestion", congestion)
    for _ in range(100):
        out = subprocess.run(["podman", "exec", CONTAINER, "cat", "/run/wt-pacs/dev-transport.json"],
                             capture_output=True, text=True)
        if out.returncode == 0 and out.stdout.strip():
            return json.loads(out.stdout)["cert_sha256"]
        time.sleep(0.2)
    sys.exit(sh("podman", "logs", CONTAINER, check=False) + "the server never wrote its transport file")


def interfaces():
    """The container's interfaces: tx packets and tx drops, from its own /proc/net/dev."""
    out = {}
    for line in sh("podman", "exec", CONTAINER, "cat", "/proc/net/dev").splitlines()[2:]:
        name, fields = line.split(":", 1)
        f = fields.split()
        out[name.strip()] = {"tx_packets": int(f[9]), "tx_dropped": int(f[11])}
    return out


def pasta_ticks():
    """utime + stime of the newest pasta process, in clock ticks; None with no pasta."""
    pid = sh("pgrep", "-n", "-x", "pasta", check=False).strip() or sh("pgrep", "-n", "-x", "pasta.avx2", check=False).strip()
    if not pid:
        return None
    f = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()
    return int(f[11]) + int(f[12])


def cpu_idle():
    f = [int(x) for x in open("/proc/stat").readline().split()[1:]]
    return f[3] + f[4], sum(f)


def client_rcvbuf_errors():
    snmp = sh("sudo", "ip", "netns", "exec", "client", "cat", "/proc/net/snmp").splitlines()
    names, values = [l.split() for l in snmp if l.startswith("Udp:")]
    return int(values[names.index("RcvbufErrors")])


def path_line(seen):
    """The server's newest `session path` line past the first `seen` such lines, as fields."""
    for _ in range(50):
        logs = subprocess.run(["podman", "logs", CONTAINER], capture_output=True, text=True)
        lines = [l for l in (logs.stdout + logs.stderr).splitlines() if "session path" in l]
        if len(lines) > seen:
            plain = re.sub(r"\x1b\[[0-9;]*m", "", lines[-1])
            return len(lines), {k: int(v) for k, v in re.findall(r"(\w+)=(\d+)\b", plain)}
        time.sleep(0.1)
    return seen, None


def qdisc_drops():
    m = re.search(r"dropped (\d+)", sh("tc", "-s", "qdisc", "show", "dev", HOST_VETH))
    return int(m.group(1)) if m else 0


def host_udp():
    """The host namespace's UDP send-buffer errors (a full socket on send: pasta's or the server's)."""
    names, values = [l.split() for l in open("/proc/net/snmp") if l.startswith("Udp:")]
    return int(values[names.index("SndbufErrors")])


def link(name):
    sh("sudo", "tc", "qdisc", "del", "dev", HOST_VETH, "root", check=False)
    if LINKS[name]:
        sh("sudo", "tc", "qdisc", "add", "dev", HOST_VETH, "root", "netem", *LINKS[name].split())


def load(cold_fill, studies, series, cert, seen):
    i0, t0, d0, p0, c0, q0, u0 = interfaces(), time.time(), client_rcvbuf_errors(), pasta_ticks(), cpu_idle(), qdisc_drops(), host_udp()
    r = subprocess.run(["sudo", "ip", "netns", "exec", "client", cold_fill, "--arm", "webtransport",
                        "--url", f"https://{SERVER_ADDR}:4433/", "--cert-sha256", cert,
                        "--bundle", f"{studies}/{series}.sbnd"], capture_output=True, text=True)
    wall = time.time() - t0
    i1, d1, p1, c1, q1, u1 = interfaces(), client_rcvbuf_errors(), pasta_ticks(), cpu_idle(), qdisc_drops(), host_udp()
    seen, path = path_line(seen)
    row = {"fill": json.loads(r.stdout)} if r.returncode == 0 else {"error": r.stderr.strip()[-400:]}
    row.update(
        wall_s=round(wall, 3),
        interfaces={n: {k: i1[n][k] - i0[n][k] for k in i1[n]} for n in i1 if n in i0},
        pasta_ticks=None if p0 is None else p1 - p0,
        host_idle=round((c1[0] - c0[0]) / max(1, c1[1] - c0[1]), 3),
        client_rcvbuf_errors=d1 - d0,
        qdisc_dropped=q1 - q0,
        host_sndbuf_errors=u1 - u0,
        path=path,
    )
    return seen, row


def main():
    image, studies, series, cold_fill = sys.argv[1:5]
    ask = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ask.json")))
    for rnd in range(ask["rounds"]):
        for pos, (arm, cc) in enumerate(order(ARMS, rnd)):
            cert = start(image, studies, series, arm, cc)
            seen, warm = 0, None
            for _ in range(20):
                link("open")
                seen, warm = load(cold_fill, studies, series, cert, seen)
                if "error" not in warm:
                    break
                time.sleep(0.5)
            print(json.dumps({"round": rnd, "pos": pos, "arm": arm, "cc": cc, "counted": False, **warm}), flush=True)
            for lpos, name in enumerate(order(list(LINKS), rnd * len(ARMS) + pos)):
                link(name)
                for k in range(ask["loads"]):
                    seen, row = load(cold_fill, studies, series, cert, seen)
                    print(json.dumps({"round": rnd, "pos": pos, "arm": arm, "cc": cc, "link": name, "link_pos": lpos,
                                      "k": k, "counted": True, **row}), flush=True)
            sh("podman", "rm", "-f", CONTAINER, check=False)
    link("open")


if __name__ == "__main__":
    main()
