# Round-by-round fluid model of the page's §1 rule on the reader's own queue (no neighbour, base RTT constant).
import random, sys
def run(noise, jitter_ms, seed, g=2.0, r_bps=103e6, b=0.026, buf=0.725, rounds=200):
    rnd=random.Random(seed); r=r_bps/8
    cubic=12000.0; samples=[]; least=None; srtt=None; above=0; held=True; let_go_at=None
    for k in range(rounds):
        cap = max(g*max(samples[-10:])*least, 4*1200) if samples and held else float('inf')
        w=min(cubic,cap)
        q=max(0.0,w-r*b)/r; q=min(q,buf)
        rtt=b+q+rnd.uniform(0,jitter_ms/1000)
        least=rtt if least is None else min(least,rtt)
        srtt=rtt if srtt is None else 0.875*srtt+0.125*rtt
        delivered=min(w,r*rtt)/rtt*(1+rnd.uniform(-noise,noise))
        samples.append(delivered)
        capped = held and cap<cubic
        if not capped: cubic = cubic*2 if cubic<1.5e6 else cubic+1200*w/1200/ (w/1200)  # slow start then slow growth
        if held:
            above = above+1 if srtt>g*least else 0
            if above>=20: held=False; let_go_at=k
        elif srtt<g*least: held=True; above=0
    return let_go_at, round(srtt*1000)
for noise,jit in [(0,0),(0.05,0),(0,5),(0.1,8)]:
    print("rate noise ±%d%%, RTT jitter 0–%d ms:"%(noise*100,jit), [run(noise,jit,s) for s in range(3)])
