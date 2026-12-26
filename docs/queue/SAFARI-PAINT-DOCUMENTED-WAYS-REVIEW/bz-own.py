# The review's own search: other words than the page's, every component, created since 2022-01-01.
import json, urllib.parse, urllib.request, time
TERMS = [("short_desc","OffscreenCanvas"), ("short_desc","offscreen"), ("short_desc","worker"),
         ("short_desc","transferFromImageBitmap"), ("longdesc","transferFromImageBitmap"),
         ("longdesc","commitToPlaceholder"), ("longdesc","surfaceBufferToImageBuffer"),
         ("longdesc","prepareForDisplay"), ("longdesc","RemoteGraphicsContextGL"),
         ("longdesc","15 seconds"), ("longdesc","15s timeout"), ("longdesc","IPC timeout"),
         ("short_desc","hang"), ("short_desc","freeze"), ("short_desc","frozen"), ("short_desc","stall"),
         ("short_desc","unresponsive"), ("short_desc","WebGL"), ("short_desc","not updating"),
         ("short_desc","blank"), ("longdesc","GetShareableBitmap"), ("longdesc","FlushContext"),
         ("longdesc","WorkerAnimationController"), ("longdesc","didBecomeUnresponsive")]
out, log = {}, []
for field, term in TERMS:
    q = [("product","WebKit"),("f1",field),("o1","substring"),("v1",term),
         ("f2","creation_ts"),("o2","greaterthaneq"),("v2","2022-01-01"),
         ("include_fields","id,summary,status,resolution,creation_time,component"),("limit","0")]
    url = "https://bugs.webkit.org/rest/bug?" + urllib.parse.urlencode(q)
    for a in range(3):
        try: d = json.load(urllib.request.urlopen(url, timeout=180)); break
        except Exception as e: err = e; time.sleep(5)
    else: log.append((field, term, "ERR "+str(err))); continue
    bugs = d.get("bugs", []); log.append((field, term, len(bugs)))
    for b in bugs: out.setdefault(b["id"], dict(b, hits=[]))["hits"].append(f"{field}:{term}")
    time.sleep(1)
json.dump(out, open("bz-own.json","w"), indent=1)
for l in log: print(*l, sep="\t")
print("unique", len(out))
