import shutil,subprocess,sys,pathlib
K=pathlib.Path('/tmp/claude-0/sp/kit/lab/devices')
src=(K/'survival.py').read_text()
M=[
 ("noticed: refusal ignored", "noticed = min([t for t in (resumed, refused) if t is not None], default=None)", "noticed = resumed"),
 ("noticed: max not min", "noticed = min([t for t in (resumed, refused) if t is not None], default=None)", "noticed = max([t for t in (resumed, refused) if t is not None], default=None)"),
 ("back: ignores the held link", "back = after([at for _, at in arrivals], max(held_until, resumed or t0))", "back = after([at for _, at in arrivals], resumed or t0)"),
 ("back: ignores the resume", "back = after([at for _, at in arrivals], max(held_until, resumed or t0))", "back = after([at for _, at in arrivals], held_until)"),
 ("false: cut ignored", "false = [] if row[\"cut\"] else", "false = [] if False else"),
 ("false: changes ignored", "and not any(t - CHANGE_MS <= c <= t for c in changes)", ""),
 ("false: change after counted", "t - CHANGE_MS <= c <= t for c", "t - CHANGE_MS <= c for c"),
 ("withheld: every lost", "\"withheldFrames\": sorted({i for i, _, _, w, _ in refusals if w})", "\"withheldFrames\": sorted({i for i, _, l, w, _ in refusals if l})"),
 ("withheld: count from frames", "\"withheld\": last.get(\"withheld\")", "\"withheld\": len(refusals)"),
 ("failedOnce: includes withheld", "if lost and not w}", "if lost}"),
 ("owed: no recency", "and any(at >= t0 - OWED_MS for at in before)", ""),
 ("resumes: exact side dropped", "for side in (\"view\", \"exact\")", "for side in (\"view\",)"),
 ("resumes before t0 counted as noticed", "resumed = after(resumes, t0)", "resumed = resumes[0] if resumes else None"),
]
for name,a,b in M:
    if src.count(a)!=1: print("NOMATCH",name); continue
    d=pathlib.Path('/tmp/claude-0/sp/mut/w'); shutil.rmtree(d,ignore_errors=True); shutil.copytree(K,d)
    (d/'survival.py').write_text(src.replace(a,b))
    r=subprocess.run([sys.executable,'survival_test.py'],cwd=d,capture_output=True,text=True)
    tail=r.stderr.strip().splitlines()[-1]
    print(('KILLED ' if r.returncode else 'SURVIVED'),name,'|',tail)
