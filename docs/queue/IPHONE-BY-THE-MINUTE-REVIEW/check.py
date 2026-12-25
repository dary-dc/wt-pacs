import sys, html, re, subprocess, hashlib, os
tsv, outdir = sys.argv[1], sys.argv[2]
def norm(s):
    s = html.unescape(s).replace("\u2019","'").replace("\u2018","'").replace("\u201c",'"').replace("\u201d",'"').replace("\u2013","-").replace("\u2014","-").replace("\xa0"," ")
    return re.sub(r"\s+"," ",s).lower()
cache = {}
for line in open(tsv, encoding="utf-8"):
    url, q = line.rstrip("\n").split("\t")
    if url not in cache:
        f = os.path.join(outdir, hashlib.sha1(url.encode()).hexdigest()[:10])
        r = subprocess.run(["curl","-sSL","-m","30","-A","Mozilla/5.0","-o",f,"-w","%{http_code}",url],capture_output=True,text=True)
        raw = open(f,encoding="utf-8",errors="replace").read() if os.path.exists(f) else ""
        txt = re.sub(r"<[^>]+>"," ",re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>"," ",raw))
        cache[url] = (r.stdout, norm(txt), norm(raw), len(raw))
    code, t, raw, n = cache[url]
    hit = "text" if norm(q) in t else ("raw" if norm(q) in raw else "MISS")
    print(f"{hit}\t{code}\t{n}\t{q[:45]}\t{url}")
