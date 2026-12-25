#!/usr/bin/env python3
"""Known vulnerabilities in a shipped dependency fail; the lab's and the build tools' are reported. README.md §Prerequisites."""
import json
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB_LOCKS = ["lab/Cargo.lock", "lab/metadata-store/update-link/Cargo.lock", "lab/other-clients/h3/Cargo.lock",
             "lab/rust-app/Cargo.lock"]
NPM_LOCKS = ["client/transport/ts/package-lock.json"]


def run(*cmd, cwd=ROOT):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def patched():
    """{name: version} of each [patch.crates-io] crate, at the crates.io version scripts/patch_crate.sh starts from."""
    names = tomllib.loads((ROOT / "Cargo.toml").read_text())["patch"]["crates-io"]
    return {n: subprocess.run(["bash", "scripts/patch_crate.sh", n, "--version"], cwd=ROOT, check=True,
                              capture_output=True, text=True).stdout.strip() for n in names}


def as_registry(lock, crates):
    """The lock with each patched path crate as its crates.io original: cargo audit skips a package with no source."""
    blocks = (ROOT / lock).read_text().split("\n[[package]]\n")
    for i, block in enumerate(blocks):
        name = block.split('"')[1] if block.startswith("name = ") else None
        if name in crates and "\nsource = " not in block:
            name_line, _version, *rest = block.split("\n")
            blocks[i] = "\n".join([name_line, f'version = "{crates[name]}"',
                                   'source = "registry+https://github.com/rust-lang/crates.io-index"', *rest])
    return "\n[[package]]\n".join(blocks)


def cargo_audit(lock, crates):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "Cargo.lock"
        path.write_text(as_registry(lock, crates))
        out = run("cargo", "audit", "--json", "--file", str(path))
    if not out.stdout.strip():
        sys.exit(f"cargo audit --file {lock} failed:\n{out.stderr}")
    report = json.loads(out.stdout)
    warnings = [w for kind in report["warnings"].values() for w in kind]
    return report["vulnerabilities"]["list"], warnings


def shipped():
    """(name, "v"+version) of every package a root workspace crate outside lab/ reaches, every feature on but those
    that pull a lab crate, through a normal or build edge, on any target."""
    meta = json.loads(run("cargo", "metadata", "--no-deps", "--format-version", "1", "--locked").stdout)
    lab = {p["name"] for p in meta["packages"] if Path(p["manifest_path"]).is_relative_to(ROOT / "lab")}
    features = [f"{p['name']}/{f}" for p in meta["packages"] if p["name"] not in lab
                for f, enables in p["features"].items() if not any(e.removeprefix("dep:") in lab for e in enables)]
    args = ["cargo", "tree", "--locked", "--workspace", "--target", "all", "-e", "normal,build", "--prefix", "none",
            "-f", "{p}", "--features", ",".join(features)]
    for crate in lab:
        args += ["--exclude", crate]
    out = run(*args)
    if out.returncode:
        sys.exit(f"cargo tree failed:\n{out.stderr}")
    return {tuple(l.split()[:2]) for l in out.stdout.splitlines() if l.strip()}


def npm_audit(lock, *args):
    out = run("npm", "audit", "--json", *args, cwd=(ROOT / lock).parent)
    report = json.loads(out.stdout or "{}")
    if "vulnerabilities" not in report:
        sys.exit(f"npm audit in {lock} failed:\n{out.stdout}{out.stderr}")
    return report["vulnerabilities"]


def line(tag, lock, entry):
    adv, pkg = entry["advisory"], entry["package"]
    fixed = ", ".join(entry.get("versions", {}).get("patched", [])) or "none"
    return f"{tag} {lock}: {pkg['name']} {pkg['version']} {adv['id']} ({adv['title']}); fixed in {fixed}"


def lab_lock_follows_root():
    """Every lab/Cargo.lock package the root lock also names is at a version and source the root lock holds."""
    def entries(lock):
        return {(p["name"], p["version"], p.get("source", "")) for p in tomllib.loads((ROOT / lock).read_text())["package"]}
    root, lab = entries("Cargo.lock"), entries("lab/Cargo.lock")
    names = {n for n, _, _ in root}
    return sorted(p for p in lab - root if p[0] in names)


def main():
    failed = False
    crates = patched()
    ships = shipped()
    ships |= {(name, "v" + version) for name, version in crates.items() if any(s[0] == name for s in ships)}
    vulns, warnings = cargo_audit("Cargo.lock", crates)
    for v in vulns:
        if (v["package"]["name"], "v" + v["package"]["version"]) in ships:
            failed = True
            print(line("SHIPPED", "Cargo.lock", v))
        else:
            print(line("lab or dev only", "Cargo.lock", v))
    for w in warnings:
        if w.get("advisory"):
            print(line(f"warning ({w['kind']})", "Cargo.lock", w))
    for lock in LAB_LOCKS:
        vulns, warnings = cargo_audit(lock, crates)
        for v in vulns + [w for w in warnings if w.get("advisory")]:
            print(line("lab", lock, v))

    for lock in NPM_LOCKS:
        shipped_npm, every = (npm_audit(lock, *omit) for omit in (["--omit=dev"], []))
        for name, v in every.items():
            failed |= name in shipped_npm
            print(f"{'SHIPPED' if name in shipped_npm else 'build tool'} {lock}: {name} {v['range']} {v['severity']}")

    drift = lab_lock_follows_root()
    for name, version, source in drift:
        print(f"DRIFT lab/Cargo.lock: {name} {version} {source} is not in Cargo.lock")
    if failed or drift:
        sys.exit(1)
    print("no known vulnerability in a shipped dependency; lab/Cargo.lock follows Cargo.lock")


if __name__ == "__main__":
    main()
