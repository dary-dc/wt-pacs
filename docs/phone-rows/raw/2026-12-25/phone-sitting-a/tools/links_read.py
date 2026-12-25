"""links_read.py ROW.json: the timed links against LOCAL-LINK-PROBE.md's restated bands (frame fast-slow, fill fast-slow, ms)"""
import json,sys
B={'webSocket':((1.17,6.54),(27.3,224.1)),'scheme':((.30,2.78),(38.5,360.8)),'replyProxy':((.08,.87),(10.3,113.7)),'replyProxyBusy':((None,10.87),None),'messagePort':(None,None),'sharedBuffer':(None,None)}
def judge(v,b,band):
    if not band: return 'no band'
    lo,hi=band
    if v-b/2>hi: return f'refuted: over {hi}'
    if lo is not None and v+b/2<lo: return f'under {lo}'
    if v+b/2>hi or (lo is not None and v-b/2<lo): return 'undecided, within b/2'
    return f'inside {lo if lo is not None else 0}-{hi}'
s=json.load(open(sys.argv[1]))['summary']
for k,v in s.items():
    b=0 if k=='scheme' else v['clockBracketMedianMs']; fr,fi=B[k]
    print(f"{k:15} frame {v['frameMedianMs']:.2f} (p90 {v['frameP90Ms']:.2f}, b {b:.2f}, n {v['frames']}) {judge(v['frameMedianMs'],b,fr):22} | fill {v['fillMedianMs']:.1f} (p90 {v['fillP90Ms']:.1f}, n {v['fills']}) {judge(v['fillMedianMs'],0,fi)}")
