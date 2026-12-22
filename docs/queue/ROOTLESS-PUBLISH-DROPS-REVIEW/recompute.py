import json,sys,statistics as st
from collections import defaultdict,Counter
R=[json.loads(l) for l in open(sys.argv[1])]
C=[r for r in R if r.get('counted')]
print(len(R),len(C),Counter((r['arm'],r['cc'],r.get('link')) for r in C).most_common(1), sum('error' in r for r in R))
print('identical', Counter(r['fill']['identical'] for r in R if 'fill' in r), Counter(r['fill']['frames'] for r in R if 'fill' in r))
def tapd(r): return sum(v['tx_dropped'] for n,v in r['interfaces'].items() if n not in('lo','vh'))
g=defaultdict(list)
for r in C: g[(r['link'],r['cc'],r['arm'])].append(r)
for k in sorted(g):
    rs=g[k]; f=[r['fill']['last_ms'] for r in rs]
    pc=[r['pasta_ticks']/100/r['wall_s'] for r in rs if r['pasta_ticks'] is not None]
    tx=[sum(v['tx_packets'] for n,v in r['interfaces'].items() if n not in('lo','vh','docker0')) for r in rs]
    gbit=[23.0e6*8/(r['fill']['last_ms']/1000)/1e9 for r in rs if tapd(r)>0]
    print(k, round(st.median(f)), round(min(f)),round(max(f)), sum(tapd(r)>0 for r in rs), sum(map(tapd,rs)), sum(r['path']['lost'] for r in rs), sum(r['qdisc_dropped'] for r in rs), sum(r['host_sndbuf_errors'] for r in rs), round(max(pc),2) if pc else '-', round(st.median(pc),2) if pc else '-', min(r['host_idle'] for r in rs), sum(r['client_rcvbuf_errors'] for r in rs), (min(tx),max(tx)), [round(x,2) for x in (min(gbit),max(gbit))] if gbit else '', sum(r['path']['congestion_events'] for r in rs)/len(rs), st.median(r['path']['rtt_us'] for r in rs))
# loss = tap + rcvbuf on rootless open
for r in C:
    if r['arm']=='rootless' and r['link']=='open':
        if r['path']['lost']!=tapd(r)+r['client_rcvbuf_errors']: print('mismatch',r['round'],r['pos'],r['k'],r['path']['lost'],tapd(r),r['client_rcvbuf_errors'])
for link in('wifi','open'):
  for cc in('bbr','cubic-restart'):
    by={(r['arm'],r['round'],r['k']):r['fill']['last_ms'] for r in C if r['link']==link and r['cc']==cc}
    p=[(by[('rootless',n,k)],by[('host',n,k)]) for n in range(6) for k in range(3)]
    print(link,cc,sum(a>b for a,b in p),len(p), round(st.median(a for a,_ in p)/st.median(b for _,b in p),3), round(st.median(a/b for a,b in p),3))
w=[r for r in C if r['arm']=='rootless' and r['cc']=='cubic-restart' and r['link']=='wifi']
print('wifi rc loss', min(r['path']['lost'] for r in w), max(r['path']['lost'] for r in w), all(r['path']['lost']==r['qdisc_dropped'] for r in w), [r['host_sndbuf_errors'] for r in w][:6])
h=[r for r in C if r['arm']=='host' and r['cc']=='cubic-restart' and r['link']=='open']
print('host cubic open', sum(r['path']['lost'] for r in h), sum(r['client_rcvbuf_errors'] for r in h))
hw=[r for r in C if r['arm']=='host' and r['link']=='wifi']
print('host wifi vh tx', st.median(r['interfaces']['vh']['tx_packets'] for r in hw), st.median(r['path']['datagrams_tx'] for r in hw))
