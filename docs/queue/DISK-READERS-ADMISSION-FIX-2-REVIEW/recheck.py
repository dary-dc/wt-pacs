import csv,sys,statistics as st
P=sys.argv[1]; R=list(csv.DictReader(open(P),delimiter='\t'))
def rows(L,a): return sorted([r for r in R if r['label']==L and r['arm']==a],key=lambda r:r['round'])
print(len(R),'rows')
ring=['A4','A5','A5aa']; one=['A1','A1aa','A2']
for L in ['s1','s16','s64','s256']:
    t=lambda arms:[int(r['threads_peak']) for a in arms for r in rows(L,a)]
    rt=t(ring); ot=t(one); a3=t(['A3'])
    cpu=[st.median([int(r['cpu_ns_per_ask'])/1000 for r in rows(L,a)]) for a in ['A1','A1aa','A2','A3','A4','A5','A5aa']]
    print(L,'ring',min(rt),max(rt),len(rt),'| one',min(ot),max(ot),sum(x>4 for x in ot),'/',len(ot),'| A3',min(a3),max(a3),sum(x>4 for x in a3),'/',len(a3),
      '| per-arm max',{a:max(t([a])) for a in one},'| cpu med range %.0f-%.0f'%(min(cpu),max(cpu)))
    aa=[(int(x['threads_peak'])/int(y['threads_peak'])-1)*100 for x,y in zip(rows(L,'A1aa'),rows(L,'A1'))]
    print('   A1aa/A1 %+.0f..%+.0f'%(min(aa),max(aa)))
m=lambda L:st.median([int(r['cpu_ns_per_ask'])/1000 for r in rows(L,'A1')])
print('A1 cpu 16->64 %.0f -> %.0f %+.1f%%'%(m('s16'),m('s64'),(m('s64')/m('s16')-1)*100))
