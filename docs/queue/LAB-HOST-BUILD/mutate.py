# The build's mutants of lab/host/: python3 mutate.py <clone>/lab/host, each applied alone and lab/host/runner_test.py run.
import subprocess, sys, pathlib
root = pathlib.Path(sys.argv[1])
M = [
 ("runner.py", 'SCRIPT = re.compile(r"[a-z0-9-]+\\.sh")', 'SCRIPT = re.compile(r".+\\.sh")', "script: any path"),
 ("runner.py", 'ARG = re.compile(r"[A-Za-z0-9._:=/-]{0,128}")', 'ARG = re.compile(r".{0,128}")', "args: any character"),
 ("runner.py", 'type(t) is not int', 'not isinstance(t, int)', "timeout: a bool passes"),
 ("runner.py", 'not 1 <= t <= MAX_TIMEOUT_S', 'not 1 <= t', "timeout: no upper bound"),
 ("runner.py", 'set(job) != {"commit", "script", "args", "timeout_s"}', 'not {"commit", "script", "args", "timeout_s"} <= set(job)', "keys: extra allowed"),
 ("runner.py", '    if not branches.strip():\n        return "commit: not in a branch of wt-pacs"\n', '', "reachability: no branch check"),
 ("runner.py", '"fetch", "--prune", "--quiet"', '"fetch", "--quiet"', "fetch without --prune"),
 ("runner.py", '    if subprocess.run(["git", "-C", str(src), "cat-file"', '    if False and subprocess.run(["git", "-C", str(src), "cat-file"', "script existence unchecked"),
 ("runner.py", 'hidden[value], text, flags=re.I)', 'hidden[value], text)', "scrub: case-sensitive"),
 ("runner.py", '        text = form.sub(lambda m: hidden.get(m.group().lower(), m.group()), text)\n', '', "scrub: addresses not replaced"),
 ("runner.py", '    for value in sorted((v for v in hidden if not is_address(v)), key=len, reverse=True):', '    for value in sorted(hidden, key=len, reverse=True):', "scrub: addresses as substrings"),
 ("runner.py", 'hidden |= {parent: "<name>"', 'hidden |= {} or {parent: "<name>"', "noop-check"),
 ("runner.py", 'names(f"https://{name}/")[2:]', 'names(f"https://{name}/")[3:]', "parents dropped"),
 ("runner.py", '    "LAB_KERNEL_FLAVOUR": "<provider>",\n', '', "flavour not hidden"),
 ("runner.py", '            if is_global(m.group()):\n                return "a global address"\n', '', "leak: global address"),
 ("runner.py", '    if token and token in text:\n        return "the token"\n', '', "leak: token"),
 ("runner.py", '    if "github_pat_" in lowered:\n        return "a token\'s prefix"\n', '', "leak: prefix"),
 ("runner.py", '    if "-----BEGIN" in text:\n        return "a key block"\n', '', "leak: key block"),
 ("runner.py", '        if not is_address(value) and value in lowered:\n            return f"a host value ({placeholder})"\n', '', "leak: names"),
 ("runner.py", '            if m.group().lower() in hidden:\n                return f"a host value ({hidden[m.group().lower()]})"\n', '', "leak: host addresses"),
 ("runner.py", 'for t in [*clean, *clean.values()]', 'for t in clean.values()', "leak: paths unread"),
 ("runner.py", 'clean = {scrub(path, hidden): scrub(text, hidden)', 'clean = {path: scrub(text, hidden)', "paths unscrubbed"),
 ("runner.py", 'clean = {scrub(path, hidden): scrub(text, hidden) for path, text in texts.items()}', 'clean = dict(texts)', "texts unscrubbed"),
 ("runner.py", 'path.read_text()\n', 'path.read_text(errors="replace")\n', "binary accepted"),
 ("runner.py", 'if k in ("HOME", "PATH") or k.startswith("LAB_")', 'if True', "whole environment passed"),
 ("runner.py", 'git(results, *IDENTITY, "commit"', 'git(results, "-c", "user.name=labrun", "-c", "user.email=labrun@vm-1vcpu-plan", "commit"', "host identity on commits"),
 ("runner.py", '"timed_out": time.monotonic() - clock >= job["timeout_s"]', '"timed_out": False', "timed_out never"),
 ("runner.py", '            answer(lab["results"], leftover.name, {"exit": None, "crashed": True})\n', '            pass\n', "crash unanswered"),
 ("runner.py", '        if not answered(lab, leftover.name):', '        if True:', "crash answered twice"),
 ("runner.py", '            found |= {d.rstrip("."): "<host>" for d in words[1:]}', '            pass', "search domains unread"),
 ("runner.py", 'found = {socket.gethostname(): "<host>", socket.getfqdn(): "<host>"}', 'found = {}', "hostname unread"),
 ("runner.py", 'log.seek(max(0, (work / "out").stat().st_size - OUT_BYTES))', 'log.seek(0)', "out.txt untruncated"),
 ("runner.py", 'git(src, "worktree", "remove", "--force", str(tree))', 'pass', "worktree left"),
 ("kernel.sh", 'echo "kernel=$(uname -r | cut -d- -f1)"', 'echo "kernel=$(uname -r)"', "kernel flavour printed"),
 ("kernel.sh", "ethtool -k \"$dev\" | grep -E '^[a-z-]*(segmentation|receive-offload|gro)[a-z-]*:'", 'ethtool -k "$dev"', "ethtool unfiltered"),
 ("deploy.sh", '[[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "deploy.sh: a commit is 40 lowercase hex"; exit 2; }', '', "deploy: commit unchecked"),
]
for f, old, new, label in M:
    p = root / f; src = p.read_text()
    if label == "noop-check": continue
    assert src.count(old) == 1, (label, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, root / "runner_test.py"], capture_output=True, text=True, timeout=120)
        killed = r.returncode != 0
    except subprocess.TimeoutExpired:
        killed = True
    finally:
        p.write_text(src)
    print("killed  " if killed else "SURVIVED", label)
