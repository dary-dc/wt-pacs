"""HTJ2K-TRANSPORTS-RUN-FIX-REVIEW: server->client overflow per form and arm, ranges over arms and forms (reviewer's own code)."""
import json,glob,statistics as st,sys
rows=[json.loads(l) for f in sorted(glob.glob(sys.argv[1]+'/*-run-*.jsonl')) for l in open(f) if l.strip()]
def sh(s):
    o=s['sent']+s['lost']+s['overflowed']; return s['overflowed']/o if o else None
for grp,arms in (('QUIC',('WT',"WT'",'H3')),('TCP',('H2','WS'))):
  for per in ('150','40'):
    big=[];med=[];pl=[];snt=[]
    for f in sorted({r['form'] for r in rows if r['form'].endswith(per) and not r['form'].endswith('-'+per[:0]+'x')}):
      if per=='40' and f.endswith('150'): continue
      for a in arms:
        sel=[r['relay']['server->client'] for r in rows if r['form']==f and r['arm']==a]
        big.append(sum(s['overflowed']>5000 for s in sel)/len(sel)); med.append(st.median(x for x in map(sh,sel) if x is not None))
        p=[r['relay']['server->client'] for r in rows if r['form']==f and r['arm']==a and r['kind']=='plain']
        pl.append(st.median(s['overflowed'] for s in p)); snt.append(st.median(s['sent'] for s in p))
    print(grp,per,f'>5000 {min(big):.3f}-{max(big):.3f} share {min(med):.3f}-{max(med):.3f} plain ovf {min(pl):.0f}-{max(pl):.0f} sent {min(snt):.0f}-{max(snt):.0f}')
