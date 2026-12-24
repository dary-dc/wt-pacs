"""What a name scan misses: every identifier read (not only called), CSS and HTML names, and subfeatures (options) of the APIs used,
past WebView A or iOS I in MDN data: python3 -I scan2.py data.json A I FILE..."""
import json, re, sys
data = json.load(open(sys.argv[1])); A, I = float(sys.argv[2]), float(sys.argv[3])
files = sys.argv[4:]
def ver(s, e):
    x = s.get(e); x = x[0] if isinstance(x, list) else x or {}
    v = x.get("version_added")
    if v in (None, False): return 9999.0, v
    if v is True: return 0.0, v
    m = re.match(r"≤?(\d+)(?:\.(\d+))?", str(v)); return float(f"{m.group(1)}.{m.group(2) or 0}"), v
def past(s):
    (a, va), (i, vi) = ver(s, "webview_android"), ver(s, "webview_ios")
    return (A < a < 9999 or I < i < 9999), va, vi
js = "".join(open(f).read() for f in files if not f.endswith(".html"))
js = re.sub(r"//[^\n]*|/\*.*?\*/", "", js, flags=re.S)
html = "".join(open(f).read() for f in files if f.endswith(".html"))
idents = set(re.findall(r"\b[A-Za-z_$][\w$]*\b", js)) | set(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S) and re.findall(r"\b[A-Za-z_]\w*\b", "".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))))
css = "".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)) + "".join(re.findall(r'style="([^"]*)"', html))
cssjs = " ".join(re.findall(r"['\"`]([^'\"`]*:[^'\"`]*)['\"`]", js))  # style strings set from scripts
props = set(re.findall(r"([a-z-]+)\s*:", css + " " + cssjs)) | {re.sub(r"[A-Z]", lambda m: "-" + m.group(0).lower(), p) for p in re.findall(r"\.style\.([a-zA-Z]+)", js)}
pseudos = set(re.findall(r":{1,2}([a-z-]+)", css)); ats = set(re.findall(r"@([a-z-]+)", css)); funcs = set(re.findall(r"([a-z-]+)\(", css))
els = set(re.findall(r"<([a-z][a-z0-9-]*)", html)); attrs = set(re.findall(r"\s([a-z-]+)=", html)) | set(re.findall(r"\s([a-z-]+)[\s>]", html))
out = []
def walk(node, path, pick):
    for k, v in node.items():
        if k == "__compat":
            p, va, vi = past(v["support"])
            if p and pick(path): out.append((".".join(path), va, vi))
        elif isinstance(v, dict): walk(v, path + [k], pick)
clean = lambda k: k.replace("_static", "")
walk(data["api"], ["api"], lambda p: p[1] in idents or (p[1] in ("Window","WorkerGlobalScope","DedicatedWorkerGlobalScope","Navigator","WorkerNavigator","Document","HTMLElement","Element","HTMLCanvasElement","HTMLInputElement","HTMLButtonElement") and len(p)>2 and clean(p[2]) in idents))
walk(data["javascript"], ["javascript"], lambda p: len(p)>2 and p[2] in idents and (len(p)<4 or clean(p[3]) in idents or p[1]!="builtins"))
walk(data["css"]["properties"], ["css", "properties"], lambda p: p[2] in props)
walk(data["css"]["selectors"], ["css", "selectors"], lambda p: p[2] in pseudos)
walk(data["css"]["at-rules"], ["css", "at-rules"], lambda p: p[2] in ats)
walk(data["css"]["types"], ["css", "types"], lambda p: p[2] in funcs or (len(p) > 3 and p[3] in funcs))
walk(data["html"]["elements"], ["html", "elements"], lambda p: p[2] in els and (len(p) == 3 or p[3] in attrs))
walk(data["html"]["global_attributes"], ["html", "global_attributes"], lambda p: p[2] in attrs)
for row in out: print(*row, sep="\t")
