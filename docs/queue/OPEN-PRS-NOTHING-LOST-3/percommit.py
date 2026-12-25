import subprocess,sys,json
n=sys.argv[1]; S=sys.argv[2]
mb=[x['mb'] for x in json.load(open(f'{S}/cmp.json')) if str(x['n'])==n][0]
R=set()
for f in subprocess.run(['git','ls-tree','-r','--name-only','origin/claude/release-v0','docs','lab'],capture_output=True,text=True).stdout.split():
    if f.endswith(('.md','.py','.mjs','.js')):
        R|={l.strip() for l in subprocess.run(['git','show',f'origin/claude/release-v0:{f}'],capture_output=True,text=True,errors='replace').stdout.splitlines() if len(l.strip())>=25}
for c in subprocess.run(['git','rev-list','--reverse',f'{mb}..refs/pr/{n}'],capture_output=True,text=True).stdout.split():
    d=subprocess.run(['git','show','--format=','-U0',c,'--',':!docs/queue',':!docs/lines'],capture_output=True,text=True,errors='replace').stdout
    a=[l[1:].strip() for l in d.splitlines() if l.startswith('+') and not l.startswith('+++') and len(l[1:].strip())>=25]
    if a: print(c[:9],subprocess.run(['git','log','-1','--format=%ad',  '--date=short',c],capture_output=True,text=True).stdout.strip(),f"{sum(x in R for x in a)}/{len(a)}",subprocess.run(['git','log','-1','--format=%s',c],capture_output=True,text=True).stdout.strip()[:90])
