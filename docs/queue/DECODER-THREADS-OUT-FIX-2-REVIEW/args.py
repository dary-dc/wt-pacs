import re,sys,subprocess
files=subprocess.run(["git","ls-files","lab","client"],capture_output=True,text=True).stdout.split()
n=0
for f in files:
    if not re.search(r'\.(m?js|ts|html)$',f): continue
    s=open(f,errors="ignore").read()
    for m in re.finditer(r'(?<![\w.])instantiate\(|\)\.instantiate\(',s):
        i=m.end();d=1;c=0;
        while i<len(s) and d:
            ch=s[i]
            if ch in "([{":d+=1
            elif ch in ")]}":d-=1
            elif ch=="," and d==1:c+=1
            i+=1
        n+=1
        line=s.count("\n",0,m.start())+1
        if c!=1: print(f"{f}:{line}: {c+1} args: {s[m.start():i][:120]!r}")
print("calls",n)
