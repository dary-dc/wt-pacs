# Reviewer's independent round model of the drain-round rule (theory). Differs from the page's model:
# least and the rate filter learnt from samples, start from slow start, smoothed RTT as an EWMA, and the delay
# noise either per packet (iid) or held for a whole round (correlated). One flow, own queue, base RTT constant.
import random
MTU=1452
LINKS={"cellular median":(103e6,.026,.725),"cellular slow tail":(18e6,.052,.725),"Wi-Fi median":(218e6,.010,.240),"wired":(50e6,.020,.100)}
def run(link,noise,jit,seed,corr,secs=30.0,g=2.0,every=2.0,pas=1.25,alarm=3.0):
    R,b,buf=LINKS[link]; r=R/8; rnd=random.Random(seed)
    cub=10*MTU; samples=[]; least=None; srtt=None; mode="hold"; pr=0; since=0.0; t=0.0
    lets=None; probes=0; sent=0.0; cap_time=0.0; qsum=0.0
    while t<secs:
        top=max(samples[-10:]) if samples else None
        if mode=="free" or top is None: w=cub
        elif pr: w=max(top*least,4*MTU)
        else: w=min(cub,max(g*top*least,4*MTU))
        off=rnd.uniform(0,jit) if corr else None
        q=min(max(0.0,w-r*(b+(off if corr else jit/2)))/r,buf)
        base_round=b+(off if corr else jit/2)
        rtt=base_round+q
        n=max(1,min(64,int(w/MTU)))
        per=[rtt+(rnd.uniform(-.0005,.0005) if corr else rnd.uniform(-jit/2,jit/2)) for _ in range(n)]
        ls=min(per); least=ls if least is None else min(least,ls)
        srtt=rtt if srtt is None else .875*srtt+.125*rtt
        deliv=min(w,r*rtt); smp=deliv/rtt*(1+rnd.uniform(-noise,noise))
        if not pr or (top is not None and smp>top): samples.append(smp)
        sent+=deliv; cap_time+=r*rtt; qsum+=q*rtt; t+=rtt
        capped= mode=="hold" and top is not None and w<cub
        if not capped and mode=="hold" and top is not None and not pr: pass
        if mode=="free" or top is None or not (w<cub or pr):
            cub = cub*2 if cub<buf*r*4 else cub+MTU*int(w/MTU)
        if mode!="hold" or top is None: continue
        if pr==0:
            since+=rtt
            if since>=every or srtt>alarm*least: pr,since=1,0.0; probes+=1
        elif ls<=pas*least: pr=0 if pr>=2 else 2
        elif pr==2: pr,samples=3,[smp]
        elif pr==3: mode,lets="free",round(t,2)
        else: pr=2
    return lets, round(1000*qsum/t,1), round(sent/cap_time,4), probes
for corr in (False,True):
    print("delay noise", "held a whole round (correlated)" if corr else "per packet (iid)")
    for link in LINKS:
        for noise,jit in [(0,0),(.05,0),(0,.005),(.10,.008)]:
            res=[run(link,noise,jit,s,corr) for s in range(5)]
            print(f"  {link}, ±{noise:.0%}, 0–{jit*1000:.0f} ms: let go at s / queue ms / fill / probes:",res)
