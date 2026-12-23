"""phone-net.jsonl -> its network events with every address, name and unlisted field dropped: netrows.py OUT"""
import json,os,re,sys
pat=re.compile(r'EVENT_NETWORK_INFO_CHANGED|notifyType CALLBACK_LOST|Switching to new default network for'); n=0
with open(sys.argv[1],'w') as w:
    for l in open(os.environ['OUT']+'/phone-net.jsonl'):
        r=json.loads(l); L=r.get('line','')
        if r['source']=='clock': out={k:r[k] for k in ('source','phone_ms','host_before_ms','host_after_ms','host_ms') if k in r}
        elif r['source']=='logcat':
            m=pat.search(L)
            if not m: continue
            net=re.search(r'\[\d+ (WIFI|CELLULAR)\]',L); ch=re.search(r'going from \w+ to \w+',L)
            out={'source':'logcat','host_ms':r['host_ms'],'phone_ms':r.get('phone_ms'),'line':m[0]+(' '+net[0] if net else '')+(' '+ch[0] if ch else '')}
        else:
            m=re.search(r'(Deleted )?\d+: (wlan0|rmnet_data\d+)\s+(inet6?) ',L)
            if not m: continue
            out={'source':'ip','host_ms':r['host_ms'],'line':f"{m[1] or ''}{m[2]} {m[3]} <address>"}
        w.write(json.dumps(out)+'\n'); n+=1
print(n,'rows')
