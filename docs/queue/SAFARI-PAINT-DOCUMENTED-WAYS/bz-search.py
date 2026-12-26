import json, sys, urllib.parse, urllib.request, time
COMPS = ["Canvas","WebGL","WebGPU","Compositing","WebKit2","WebKit Process Model","ANGLE","New Bugs"]
TERMS = ["OffscreenCanvas","offscreen canvas","transferControlToOffscreen","placeholder","flushDrawingContext",
         "FlushContextSync","StreamConnection","stream connection","timeout","GPU process unresponsive",
         "became unresponsive","context lost","contextlost","lost context","transferToImageBitmap","bitmaprenderer"]
out = {}
log = []
for term in TERMS:
    for field in ("short_desc","longdesc"):
        q = [("product","WebKit"),("f1",field),("o1","substring"),("v1",term),
             ("f2","creation_ts"),("o2","greaterthaneq"),("v2","2022-01-01"),
             ("include_fields","id,summary,status,resolution,creation_time,component,last_change_time"),("limit","0")]
        q += [("component",c) for c in COMPS]
        url = "https://bugs.webkit.org/rest/bug?" + urllib.parse.urlencode(q)
        for a in range(3):
            try:
                d = json.load(urllib.request.urlopen(url, timeout=120)); break
            except Exception as e:
                err = e; time.sleep(5)
        else:
            log.append((term, field, "ERR "+str(err))); continue
        bugs = d.get("bugs", [])
        log.append((term, field, len(bugs)))
        for b in bugs:
            out.setdefault(b["id"], dict(b, hits=[]))["hits"].append(f"{field}:{term}")
        time.sleep(1)
json.dump(out, open("bugs.json","w"), indent=1)
for l in log: print(*l, sep="\t")
print("unique", len(out))
