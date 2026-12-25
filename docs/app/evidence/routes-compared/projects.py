import json, urllib.request, urllib.parse, sys
P = sys.argv[2:]
out={}
for p in P:
    try: d=json.load(urllib.request.urlopen("https://api.deps.dev/v3/projects/"+urllib.parse.quote(p,safe=''),timeout=30))
    except Exception as e: print(p,"ERR",e); continue
    sc=d.get("scorecard") or {}
    chk={c["name"]:(c.get("score"),c.get("reason")) for c in sc.get("checks",[])}
    r={"license":d.get("license"),"stars":d.get("starsCount"),"open_issues":d.get("openIssuesCount"),"scorecard_date":sc.get("date"),"overall":sc.get("overallScore"),
       **{k:chk.get(k) for k in ("Maintained","Contributors","Vulnerabilities","Security-Policy","Code-Review","Fuzzing")}}
    out[p]=r; print(p, json.dumps(r)[:600], flush=True)
json.dump(out,open(sys.argv[1],"w"),indent=1)
