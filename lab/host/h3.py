#!/usr/bin/env python3
"""Arm S of the HTTP/3 comparison: nginx from the product's web image on TCP and UDP 4434 for `seconds`, serving the
harness page and each series' frames as files beside their SHA-256 manifest; removed at the end, whatever happened.
docs/transport/delivery-prior-art.md §8.1.

  h3.sh <seconds> <series>...    each series STUDIES/<id>.sbnd, or lab/host/h3-data/<id>.sbnd; an MP4 beside it is served too
  h3.sh phone <seconds> <workers> <series>...   the phone's cells: `workers` 1 or 2, the error log at info, both logs'
                                  client addresses labelled; docs/transport/evidence/h3-fetch.md §The rule for the phone's cells
  h3.sh place                     lab/host/h3-data/'s series copied into STUDIES (never over another), the server restarted
"""
import hashlib
import ipaddress
import json
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "net-client"))
from scrub import IPV4, IPV6  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = HERE / "h3-data"
PAGE = ROOT / "lab/net-client/h3"
SESSION_JS = ROOT / "client/transport/ts/dist/session.js"
PORT = 4434
NAME = "wt-pacs-h3"
IMAGE = "wt-pacs-web"
SERIES = re.compile(r"[A-Za-z0-9_-]{1,22}")
MAX_SECONDS = 3000
LOG_BYTES = 768 * 1024

CONFIG = """\
worker_processes auto;
pid /tmp/h3.pid;
error_log stderr notice;
events { worker_connections 1024; }
http {
    types { text/html html; text/javascript js; application/json json; video/mp4 mp4; }
    default_type application/octet-stream;
    log_format h3 '$msec $server_protocol $status $body_bytes_sent $request_time "$request_method $request_uri" "$http_range"';
    access_log /results/access.log h3;
    http3_stream_buffer_size 4m;
    quic_gso on;
    ssl_early_data off;
    server {
        listen 4434 quic reuseport;
        listen 4434 ssl;
        http2 on;
        ssl_certificate /tls/cert.pem;
        ssl_certificate_key /tls/key.pem;
        root /srv/h3;
        location / {
            add_header Alt-Svc 'h3=":4434"; ma=86400' always;
            add_header Cache-Control no-store always;
            add_header Access-Control-Allow-Origin * always;
            add_header Access-Control-Expose-Headers Content-Range always;
            add_header Timing-Allow-Origin * always;
        }
    }
}
"""


def phone_config(workers):
    """CONFIG with `workers` worker processes, nginx's info lines ("quic migrated to path") kept, each GET's client address."""
    return (CONFIG.replace("worker_processes auto;", f"worker_processes {workers};")
            .replace("error_log stderr notice;", "error_log /results/error.log info;")
            .replace('"$http_range"\';', '"$http_range" $remote_addr $remote_port\';'))


def labelled(texts):
    """Each text with every IP address replaced by `remote-N`, one N an address across all of them, in order of first sight."""
    labels = {}

    def label(m):
        try:
            ipaddress.ip_address(m.group())
        except ValueError:
            return m.group()
        return labels.setdefault(m.group(), f"remote-{len(labels) + 1}")

    out = []
    for text in texts:
        for form in (IPV4, IPV6):
            text = form.sub(label, text)
        out.append(text)
    return out


def tail(data):
    """The last LOG_BYTES of a log from a line's start, so no address is cut in two."""
    if len(data) <= LOG_BYTES:
        return data
    data = data[-LOG_BYTES:]
    return data[data.find(b"\n") + 1:]


def bundle(path):
    """(metadata, [(offset, length)]) of an SBND file: docs/FIXTURES.md §SBND series bundle."""
    with open(path, "rb") as f:
        magic, version, meta_len, count = struct.unpack("<4sIII", f.read(16))
        if magic != b"SBND" or version != 1:
            raise ValueError(f"{path.name}: not an SBND version 1 bundle")
        table = [struct.unpack("<QI", f.read(12)) for _ in range(count)]
        return json.loads(f.read(meta_len)), table


def mp4_samples(data):
    """Each `mdat`'s payload as (start, end) in `data`: the element writer puts one sample in each fragment's mdat."""
    found, at = [], 0
    while at + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        if size < 8 or at + size > len(data):
            raise ValueError(f"a box at {at} overruns the file")
        if kind == b"mdat":
            found.append((at + 8, at + size))
        at += size
    return found


def sha(data):
    return hashlib.sha256(data).hexdigest()


def content(series, studies, out):
    """`out/h3/data/<id>/`: `f/NNN` a frame each, `all` every frame in order, `<id>.mp4` if one is given, and `manifest.json`
    with each frame's offset, length and SHA-256 in `all` (and each sample's in the MP4)."""
    manifests = {}
    for sid in series:
        source = studies / f"{sid}.sbnd" if (studies / f"{sid}.sbnd").exists() else DATA / f"{sid}.sbnd"
        meta, table = bundle(source)
        target = out / "h3" / "data" / sid
        (target / "f").mkdir(parents=True)
        frames, at = [], 0
        with open(source, "rb") as src, open(target / "all", "wb") as whole:
            for i, (offset, length) in enumerate(table):
                src.seek(offset)
                data = src.read(length)
                (target / "f" / f"{i:03d}").write_bytes(data)
                whole.write(data)
                frames.append({"offset": at, "length": length, "sha256": sha(data)})
                at += length
        manifest = {"series": sid, "codec": meta.get("codec", "htj2k"), "frameCount": len(table), "frames": frames,
                    "bytes": at, "allSha256": sha((target / "all").read_bytes())}
        mp4 = next((p for p in (source.with_suffix(".mp4"), DATA / f"{sid}.mp4") if p.exists()), None)
        if mp4:
            data = mp4.read_bytes()
            (target / f"{sid}.mp4").write_bytes(data)
            samples = [{"end": end, "length": end - start, "sha256": sha(data[start:end])} for start, end in mp4_samples(data)]
            described = Path(f"{mp4}.json")
            manifest["mp4"] = {"file": f"{sid}.mp4", "bytes": len(data), "sha256": sha(data), "samples": samples,
                               "overFrames": len(data) - sum(s["length"] for s in samples),
                               "codecs": json.loads(described.read_text())["codecs"] if described.exists() else None}
        (target / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
        manifests[sid] = manifest
    return manifests


def page(out):
    """The harness page and the product's transport client, as S serves them at /h3/."""
    shutil.copytree(PAGE, out / "h3", dirs_exist_ok=True)
    shutil.copy(SESSION_JS, out / "h3" / "session.js")


def port_taken(run=subprocess.run):
    return bool(run(["ss", "-Htuln", f"sport = :{PORT}"], capture_output=True, text=True).stdout.strip())


def deploy_env(src):
    return dict(line.split("=", 1) for line in Path(src, "deploy/.env").read_text().splitlines() if "=" in line)


def docker(*args, check=True):
    return subprocess.run(["docker", *args], check=check, capture_output=True, text=True)


def settings(src):
    """What each arm runs, printed before any check: nginx -V and the image, W's server command and quinn's version."""
    print(f"S image {docker('image', 'inspect', '-f', '{{index .RepoDigests 0}}', IMAGE).stdout.strip()}")
    print(docker("run", "--rm", "--entrypoint", "nginx", IMAGE, "-V").stderr.strip())
    servers = docker("ps", "-q", "--filter", "label=com.docker.compose.project=wt-pacs",
                     "--filter", "label=com.docker.compose.service=server").stdout.split()
    for s in servers:
        print("W " + docker("inspect", "-f", "{{.Config.Image}} {{.Config.Cmd}} {{.State.Status}}", s).stdout.strip())
    lock = Path(src, "Cargo.lock").read_text()
    print("W quinn " + " ".join(re.findall(r'name = "quinn"\nversion = "([^"]+)"', lock)))


def serve(seconds, series, env, workers=None):
    if port_taken():
        print(f"h3.sh: {PORT} is taken (the pair's exact server, or ceiling.sh?)")
        return 3
    results = Path(env["RESULTS"])
    tls = deploy_env(env["LAB_SRC"])["TLS_DIR"]
    studies = Path(deploy_env(env["LAB_SRC"])["STUDIES"])
    settings(env["LAB_SRC"])
    with tempfile.TemporaryDirectory(dir=env.get("HOME")) as scratch:
        out = Path(scratch, "srv")
        manifests = content(series, studies, out)
        page(out)
        os.chmod(scratch, 0o755)
        for d in out.rglob("*"):
            os.chmod(d, 0o755 if d.is_dir() else 0o644)
        (results / "manifests.json").write_text(json.dumps(manifests, indent=1) + "\n")
        conf = Path(scratch, "h3.conf")
        config = CONFIG if workers is None else phone_config(workers)
        conf.write_text(config)
        print(f"S config\n{config}")
        logs = Path(scratch, "logs")
        logs.mkdir(mode=0o777)
        os.chmod(logs, 0o777)
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
        docker("rm", "-f", NAME, check=False)
        try:
            docker("run", "-d", "--name", NAME, "--network", "host", "-v", f"{out}:/srv/h3:ro", "-v", f"{conf}:/etc/nginx/h3.conf:ro",
                   "-v", f"{tls}:/tls:ro", "-v", f"{logs}:/results", "--entrypoint", "nginx", IMAGE,
                   "-c", "/etc/nginx/h3.conf", "-g", "daemon off;")
            print(f"S started, serving {seconds} s from {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)
            time.sleep(1)
            print(own_check(env, series), flush=True)
            time.sleep(max(0, seconds - 1))
        finally:
            print(docker("logs", "--tail", "50", NAME, check=False).stderr.strip())
            docker("rm", "-f", NAME, check=False)
            write_logs(logs, results, workers is not None)
            print(f"ended {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}; {NAME} removed", flush=True)
    return 0


def write_logs(logs, results, phone):
    """access.log as it is, or in phone mode with error.log, both labelled: their addresses are the phone's networks'."""
    names = ["access.log", "error.log"] if phone else ["access.log"]
    texts = [tail(Path(logs, n).read_bytes()).decode(errors="replace") if Path(logs, n).exists() else None for n in names]
    if phone:
        texts = labelled(t or "" for t in texts)
    for name, text in zip(names, texts):
        if text is not None:
            (results / name).write_text(text)


def own_check(env, series):
    """The page and each manifest fetched over TCP at the host's own address, as health.sh dials it: status and bytes."""
    name, addr = env.get("LAB_NAME", "localhost"), env.get("LAB_PRIVATE_ADDR", "127.0.0.1")
    lines = []
    for path in ["h3/", "h3/session.js", *(f"h3/data/{sid}/manifest.json" for sid in series)]:
        r = subprocess.run(["curl", "-sS", "-m", "10", "-o", "/dev/null", "-w", "%{http_code} %{size_download} %{http_version}",
                            "--resolve", f"{name}:{PORT}:{addr}", f"https://{name}:{PORT}/{path}"], capture_output=True, text=True)
        lines.append(f"own check /{path}: {r.stdout or r.stderr.strip()}")
    return "\n".join(lines)


def place(env):
    """Each series of lab/host/h3-data copied into STUDIES as root (labrun cannot write it), then the server restarted."""
    studies = deploy_env(env["LAB_SRC"])["STUDIES"]
    files = sorted(p.name for p in DATA.iterdir() if p.suffix == ".sbnd" or p.name.endswith(".metadata.json"))
    if not files:
        print("h3.sh place: nothing in lab/host/h3-data")
        return 2
    copy = docker("run", "--rm", "-v", f"{DATA}:/from:ro", "-v", f"{studies}:/studies", "--entrypoint", "sh", IMAGE, "-c",
                  'cd /from && for f in "$@"; do if [ -e "/studies/$f" ]; then cmp -s "$f" "/studies/$f" || { echo "$f differs"; exit 4; };'
                  ' else cp "$f" /studies/ && chmod a+r "/studies/$f"; fi; done', "sh", *files, check=False)
    if copy.returncode:
        print(f"h3.sh place: nothing restarted; STUDIES holds another {copy.stdout.strip()}")
        return 4
    print("placed " + " ".join(files))
    for s in docker("ps", "-q", "--filter", "label=com.docker.compose.project=wt-pacs",
                    "--filter", "label=com.docker.compose.service=server").stdout.split():
        docker("restart", s)
        for _ in range(60):
            if docker("inspect", "-f", "{{.State.Health.Status}}", s).stdout.strip() == "healthy":
                break
            time.sleep(2)
        print(f"server restarted: {docker('inspect', '-f', '{{.State.Health.Status}}', s).stdout.strip()}")
    return 0


def main(args, env=os.environ):
    if args == ["place"]:
        return place(env)
    if args[:1] == ["phone"]:
        if len(args) < 4 or args[2] not in ("1", "2"):
            print("h3.sh phone <seconds> <workers, 1 or 2> <series>...")
            return 2
        args, workers = [args[1], *args[3:]], int(args[2])
    else:
        workers = None
    if len(args) < 2 or not args[0].isdigit() or not 1 <= int(args[0]) <= MAX_SECONDS or not all(map(SERIES.fullmatch, args[1:])):
        print(f"h3.sh <seconds, 1 to {MAX_SECONDS}> <series>...  |  h3.sh phone <seconds> <workers> <series>...  |  h3.sh place")
        return 2
    return serve(int(args[0]), args[1:], env, workers)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
