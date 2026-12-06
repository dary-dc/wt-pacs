#!/usr/bin/env python3
"""M-R2 (README.md): bytes on the wire of rsync's metadata call for ct and the synthetic 2 000, by compression.

usage: measure.py LAB TREE WORK OUT [--runs N]   one JSON line per call appended to OUT
LAB lab/metadata-store at main ab2cc0fb0, TREE the parser's output for ct, WORK emptied and reused.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COMPRESSION = {"none": [], "zlib": ["-z", "--zc=zlib"], "zstd-1": ["-z", "--zc=zstd", "--zl=1"], "z": ["-z"]}
STATS = {"file_list_size": r"File list size: ([\d,]+)", "total_sent": r"Total bytes sent: ([\d,]+)",
         "total_received": r"Total bytes received: ([\d,]+)"}
FRAME_DIRS = ("G", "P", "R")


def write_tree(root: str, files: dict) -> None:
    for rel, data in files.items():
        os.makedirs(os.path.join(root, os.path.dirname(rel)), exist_ok=True)
        with open(os.path.join(root, rel), "wb") as fh:
            fh.write(data)


def spread_mtimes(root: str, rels: list) -> None:
    """Each file and directory its own second, as a tree written over a long exam would have."""
    base = 1_764_000_000
    for i, rel in enumerate(sorted(rels)):
        os.utime(os.path.join(root, rel), (base + i, base + i))
    dirs = sorted({d for rel in rels for d in parent_dirs(rel)}, reverse=True)
    for i, d in enumerate(dirs):
        os.utime(os.path.join(root, d), (base + len(rels) + i,) * 2)


def parent_dirs(rel: str) -> list:
    parts = rel.split("/")[:-1]
    return ["/".join(parts[:i]) for i in range(1, len(parts) + 1)]


def fixtures(lab: str, tree: str, work: str) -> dict:
    sys.path.insert(0, os.path.join(lab, "sync"))
    import sync
    groups = sync.tree_groups(tree)
    exam = next(g for g in groups if g.level == "exam")
    exam_dir = os.path.dirname(os.path.join(tree, exam.path))
    ct = {os.path.relpath(os.path.join(tree, g.path), exam_dir): g.data for g in groups}
    syn = {os.path.relpath(os.path.join(tree, g.path), exam_dir): g.data for g in sync.synthetic(groups, 2000)}
    out = {}
    for name, files in (("ct", ct), ("2000", syn)):
        for mtimes in ("written", "spread"):
            root = os.path.join(work, f"{name}-{mtimes}")
            write_tree(root, files)
            if mtimes == "spread":
                spread_mtimes(root, list(files))
            out[f"{name}-{mtimes}"] = (root, sorted(files))
    return out


def call(root: str, rels: list, shape: str, comp: str, dry: bool, work: str) -> dict:
    dest, count, listing = (os.path.join(work, n) for n in ("dest", "count", "unit.list"))
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(dest)
    rsh = ["-e", f"{sys.executable} {os.path.join(HERE, 'count.py')}"]
    common = ["rsync", "-t", "--cc=xxh128", "-ii", "--stats", "--debug=nstr", *COMPRESSION[comp], *rsh]
    if shape == "files-from":
        with open(listing, "wb") as fh:
            fh.write(b"".join(r.encode() + b"\0" for r in rels))
        cmd = [*common, f"--files-from={listing}", "--from0", root + "/", f"x:{dest}/"]
    else:
        series = os.path.join(root, next(r for r in rels if "/" in r).split("/")[0])
        excludes = [f"--exclude={d}/" for d in FRAME_DIRS]
        cmd = [*common, "-r", *excludes, series + "/", f"x:{dest}/"]
    if dry:
        cmd.insert(1, "--dry-run")
    done = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, "MR2_COUNT": count})
    if done.returncode != 0:
        raise SystemExit(f"{cmd}: exit {done.returncode}: {done.stderr[-400:]}")
    up, down = (int(x) for x in open(count).read().split())
    row = {"to_server": up, "from_server": down,
           "entries": sum(1 for line in done.stdout.splitlines() if re.match(r"^[<>ch.*]\S{10} ", line)),
           "negotiated": sorted({m for m in re.findall(r"(?i)compress[^\n]*", done.stdout + done.stderr)})}
    for key, pattern in STATS.items():
        row[key] = int(re.search(pattern, done.stdout).group(1).replace(",", ""))
    return row


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("lab"), ap.add_argument("tree"), ap.add_argument("work"), ap.add_argument("out")
    ap.add_argument("--runs", type=int, default=3)
    a = ap.parse_args()
    shutil.rmtree(a.work, ignore_errors=True)
    fx = fixtures(a.lab, a.tree, a.work)
    cells = [(f, s, c, d) for f in fx for s in ("files-from", "tree") for c in COMPRESSION for d in (True, False)]
    version = subprocess.run(["rsync", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    with open(a.out, "a") as out:
        for run in range(a.runs):
            order = cells[run * 7 % len(cells):] + cells[:run * 7 % len(cells)]
            for fixture, shape, comp, dry in order:
                root, rels = fx[fixture]
                row = {"run": run, "fixture": fixture, "shape": shape, "compression": comp,
                       "call": "dry-run" if dry else "whole", "files": len(rels), "rsync": version,
                       **call(root, rels, shape, comp, dry, a.work)}
                out.write(json.dumps(row) + "\n")
                out.flush()


if __name__ == "__main__":
    main()
