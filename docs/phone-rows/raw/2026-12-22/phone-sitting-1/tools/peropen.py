import json,os,sys
sys.path.insert(0,os.environ['S']+'/tree/lab/phone')
import viewer_cells as v
bad={'nearby':0,'on-demand':0}; n={'nearby':0,'on-demand':0}; held=0
for l in open(os.environ['OUT']+'/viewer-switch-0318beb2d.jsonl'):
    r=json.loads(l)
    if r['kind']!='open' or r['cell']!='S': continue
    if not r['ok']: print(r['pair'],r['arm'],'FAILED',r['failure']); continue
    m=v.across_switch(r); a=r['arm']; n[a]+=1
    w=m['S: longest wait across it, ms']; u=m['S: steps across it passed by unpainted']; lim=100 if a=='nearby' else 1000
    hit=u>0 or (w or 0)>lim; bad[a]+=hit
    ph=r['phases'][0]; off=ph['startMs']+r['switches'][0]['s']*1000; on=ph['startMs']+r['switches'][1]['s']*1000
    slow=[(round((s[0]-off)/1000,1),s[1],None if s[2] is None else round(s[2])) for s in r['report']['steps'][ph['from']:ph['to']] if s[0]>=off and (s[2] is None or s[2]>100)]
    print(r['pair'],a,'max',w,'unpainted',u,'held',m['S: frames held at Wi-Fi off'],'decodedAhead',r['report']['view'].get('decodedAhead'),'fill',r['fillMs'],'C',r['device']['batteryC'],'| s after off, frame, wait:',slow[:9])
print('over the rule:',bad,'of',n)
