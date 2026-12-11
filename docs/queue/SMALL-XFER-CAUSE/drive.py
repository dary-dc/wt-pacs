import signal, sys, time
src = open('/tmp/claude-0/work/ss_model.py').read().split('if __name__')[0]
exec(src)
b = int(sys.argv[1]); rtt = float(sys.argv[2])
out = [str(b)]
for kw in ({}, {'pace_n': 1.25}, {'pace_n': 2.0}, {'iw': 240000, 'pace_n': 1.25}):
    signal.alarm(20)
    out.append(str(round(run(b, rtt=rtt, **kw) * 1000)))
print(' '.join(out), flush=True)
