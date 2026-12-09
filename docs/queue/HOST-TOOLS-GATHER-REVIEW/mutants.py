import subprocess, shutil, sys
p="lab/host/deploy.sh"; orig=open("/tmp/claude-0/deploy.orig").read()
muts={
 "M1 overlay only with host.yml": ('  compose+=(-f "$LAB_SRC/deploy/compose.host.yml")\nfi\n[[ -z "$stats" ]] || compose+=(-f "$LAB_SRC/lab/host/compose.stats.yml")',
                                   '  compose+=(-f "$LAB_SRC/deploy/compose.host.yml")\n  [[ -z "$stats" ]] || compose+=(-f "$LAB_SRC/lab/host/compose.stats.yml")\nfi'),
 "M2 stats only as the sole word": ('if [[ ${#words[@]} -gt 0 && "${words[-1]}" == stats ]]', 'if [[ ${#words[@]} -eq 1 && "${words[-1]}" == stats ]]'),
 "M3 -stats tag dropped": ('[wt-pacs-server]="$commit${stats:+-stats}"', '[wt-pacs-server]="$commit"'),
 "M4 count check off": ('[[ ${#words[@]} -le $([[ "$mode" == pair ]] && echo 3 || echo 1) ]] ||', 'true ||'),
 "M5 pair count 4": ('echo 3 || echo 1', 'echo 4 || echo 1'),
 "M6 overlay before host.yml under pair only lost": ('[[ -z "$stats" ]] || compose+=(-f "$LAB_SRC/lab/host/compose.stats.yml")\nif [[ "$mode" == pair ]]; then\n  compose+=(--profile pair)', 'if [[ "$mode" == pair ]]; then\n  compose+=(--profile pair)'),
}
for name,(a,b) in muts.items():
    assert orig.count(a)==1, name
    open(p,"w").write(orig.replace(a,b))
    r=subprocess.run([sys.executable,"lab/host/runner_test.py"],capture_output=True,text=True)
    killer=[l for l in (r.stdout+r.stderr).splitlines() if "Error" in l or "assert" in l][:1]
    last=[l for l in r.stdout.splitlines() if l.startswith("ok")][-1:] 
    print(name, "KILLED" if r.returncode else "SURVIVED", "| last ok:", last, "|", killer)
open(p,"w").write(orig)
