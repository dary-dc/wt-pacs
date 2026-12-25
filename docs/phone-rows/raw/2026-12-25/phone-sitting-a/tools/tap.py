"""tap.py TEXT: taps the one clickable node of the front screen whose text starts with TEXT; with no TEXT, lists the texts"""
import os,re,subprocess,sys,html
adb=os.environ['ADB'].split()
def sh(*a): return subprocess.run([*adb,'shell',*a],capture_output=True,text=True).stdout
sh('uiautomator','dump','/data/local/tmp/ui.xml'); x=sh('cat','/data/local/tmp/ui.xml')
nodes=[(html.unescape(m[1]),m[2],[int(v) for v in re.findall(r'\d+',m[3])]) for m in re.finditer(r'text="([^"]*)"[^>]*?package="([^"]*)"[^>]*?bounds="([^"]*)"',x)]
nodes=[n for n in nodes if n[1].startswith('net.wtpacs')]
if len(sys.argv)<2:
    for t,p,b in nodes:
        if t: print(p,b,t[:160])
    sys.exit(0 if nodes else 1)
hit=[n for n in nodes if n[0].lower()==sys.argv[1].lower()]
if len(hit)!=1: print('no single match',[n[0][:60] for n in nodes if n[0]]); sys.exit(1)
b=hit[0][2]; sh('input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2)); print('tapped',hit[0][0])
