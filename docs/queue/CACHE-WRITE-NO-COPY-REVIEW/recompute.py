import json, statistics, sys
sys.path.insert(0, "/tmp/rv/lab/waste-client")
from table import visit
R = "/tmp/wt-ledger/docs/queue/CACHE-WRITE-NO-COPY/rows/"
for arm in ("parent","fix"):
    rows=[json.loads(l) for l in open(R+arm+".jsonl")]
    for label in ("cold","reopen"):
        v=[visit(r) for r in rows if r["label"]==label]
        def col(k,i): a=[x[k][i] for x in v]; return f"{statistics.median(a)} ({min(a)}-{max(a)})"
        print(arm,label,len(v),"R13 writes",col("R13 OPFS writes / reads",0),"reads",col("R13 OPFS writes / reads",1),
              "| R1",col("R1 frames on the wire",0),"| store cpu",col("R9 downloader busy samples, cache store inclusive",0),"busy",col("R9 downloader busy samples, cache store inclusive",1), "| copy store", col("R6 copies: cache store (file)",0))
    # per-round pairing
    print(arm,"store per round",[visit(r)["R9 downloader busy samples, cache store inclusive"][0] for r in rows if r["label"]=="cold"])
    print(arm,"busy per round",[visit(r)["R9 downloader busy samples, cache store inclusive"][1] for r in rows if r["label"]=="cold"])
