import importlib.util,statistics as st,sys
spec=importlib.util.spec_from_file_location("m","docs/transport/cubic-on-a-deep-queue.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
N=int(sys.argv[1])
for rule in ("cubic","built","A"):
  xs=[m.shared(rule,s)["share %"] for s in range(N)]
  print(rule,N,"median",st.median(xs),"min",min(xs),"max",max(xs))
