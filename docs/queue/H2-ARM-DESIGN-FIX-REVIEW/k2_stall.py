"""K2 stall, H against S, under nginx's in-turn sending with lost QUIC STREAM frames re-queued at the tail (theory, derived).
Model: 16 responses x 54 packets sent in order at a constant window w = 1.22/sqrt(p) packets per RTT (Mathis);
H (TCP): each loss event (losses within one window merged) stalls every stream ~1.25 RTT (one RTT plus RACK's quarter RTT);
S (QUIC, nginx): a loss in response k is re-sent after everything queued, so the page waits until the sender passes the end of
response k: (packets left in k after its first loss) / w RTT; the last response's hole waits for its own resend (~1.25 RTT).
A gap counts only above 0.5 RTT (K2's stall rule). Constant w ignores CUBIC's cut, which lengthens S's gap further."""
import random, statistics as st, math
def run(p, n=16, m=54, seed=1, reps=4000):
    w = 1.22 / math.sqrt(p); rnd = random.Random(seed); ratios=[]; hs=[]; ss=[]
    for _ in range(reps):
        lost = [rnd.random() < p for _ in range(n*m)]
        h = 0.0; last = -10**9
        for i, l in enumerate(lost):
            if l and i - last >= w: h += 1.25; last = i
        s = 0.0
        for k in range(n):
            pos = [j for j in range(m) if lost[k*m+j]]
            if not pos: continue
            gap = (m - pos[0]) / w if k < n-1 else 1.25
            if gap > 0.5: s += gap
        hs.append(h); ss.append(s)
    return w, st.median(hs), st.median(ss)
for p in (0.01, 0.03):
    w, h, s = run(p)
    print(f"p={p:.2f} w={w:.1f} pkts/RTT  median stall H={h:.1f} RTT  S={s:.1f} RTT  H/S={h/s:.2f}")
