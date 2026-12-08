# This review's mutants of lab/host/runner.py (LAB-HOST-BUILD-REVIEW's 14, then 7 of the fix): python3 mutate.py <clone>/lab/host, each alone, pytest -x.
import subprocess, sys, pathlib
root = pathlib.Path(sys.argv[1])
M = [
 ('    "LAB_PUBLIC_ADDR": "<addr>",\n', '', "public address not hidden"),
 ('    "LAB_PRIVATE_ADDR": "<addr>",\n', '', "private address not hidden"),
 ('    "LAB_NAME": "<name>",\n', '', "name not hidden"),
 ('    "LAB_PROVIDER": "<provider>",\n', '', "provider not hidden"),
 ('COMMIT = re.compile(r"[0-9a-f]{40}")', 'COMMIT = re.compile(r"[0-9a-f]{7,40}")', "abbreviated commit"),
 ('JOB_ID = re.compile(r"\\d{8}-\\d{4}-[a-z0-9-]+")', 'JOB_ID = re.compile(r".+")', "any job id"),
 ('git(lab["results"], *IDENTITY, "pull"', 'git(lab["results"], "pull"', "rebase under git's identity"),
 ('["timeout", "--kill-after=30", str(job["timeout_s"]), "nice", "-n", "10",', '["timeout", str(job["timeout_s"]),', "no nice, no kill-after"),
 ('if path.is_file() and not path.is_symlink():', 'if path.is_file():', "symlinks in RESULTS followed"),
 ('if size > FILES_BYTES else', 'if size > 100 * FILES_BYTES else', "RESULTS size unbounded"),
 ('key=len, reverse=True)', 'key=len)', "shorter names replaced first"),
 ('    git(lab["src"], "worktree", "prune")\n', '', "no worktree prune at start"),
 ('    return (lab["results"] / "results" / job_id).exists()', '    return False', "answered never"),
 ('"branch", "-r", "--contains"', '"branch", "-a", "--contains"', "local branches vouch too"),
]
M += [
 ('    return hidden | {s: p for v, p in hidden.items() if is_address(v) for s in reverse_dns_spellings(v)}', '    return hidden', "no reverse-DNS spellings"),
 ('    return [ip.reverse_pointer] + ([address.replace(".", "-")] if ip.version == 4 else [])', '    return [ip.reverse_pointer]', "no dashed form"),
 ('    return [ip.reverse_pointer] + ([address.replace(".", "-")] if ip.version == 4 else [])', '    return [address.replace(".", "-")] if ip.version == 4 else []', "no reversed form"),
 ('[ip.reverse_pointer] + ([address', '[ip.reverse_pointer] * (ip.version == 4) + ([address', "no ip6.arpa form"),
 ('if is_address(v) for s in', 'if is_address(v) and ipaddress.ip_address(v).is_global for s in', "only global addresses respelled"),
 ('text = re.sub(re.escape(value), hidden[value], text, flags=re.I)', 'text = re.sub(re.escape(value), hidden[value], text)', "names matched case-sensitively"),
 ('if "github_pat_" in lowered', 'if False', "token prefix not refused"),
]
for old, new, label in M:
    p = root / "runner.py"; src = p.read_text()
    assert src.count(old) == 1, (label, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-x', str(root / 'runner_test.py')], capture_output=True, text=True, timeout=180)
        killed = r.returncode != 0
    except subprocess.TimeoutExpired:
        killed = True
    finally:
        p.write_text(src)
    print("killed  " if killed else "SURVIVED", label, flush=True)
