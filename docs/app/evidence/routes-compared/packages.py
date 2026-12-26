import json, urllib.request, urllib.parse, sys
def get(u, data=None):
    req = urllib.request.Request(u, data=json.dumps(data).encode() if data else None, headers={"Content-Type":"application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        return {"error": str(e)}
q = urllib.parse.quote
OURS = {"quinn":"0.11.11","quinn-proto":"0.11.19","rustls":"0.23.46","ring":"0.17.14","wtransport":"0.7.2","tokio":"1.53.3","wgpu":"30.0.1","winit":"0.30.13","jni":"0.22.4"}  # Cargo.lock, claude/release-v0 8d8f81d40
if sys.argv[1] == "--ours":
    osv = lambda name, **v: get("https://api.osv.dev/v1/query", {"package":{"name":name,"ecosystem":"crates.io"}, **v}).get("vulns", [])
    row = lambda x: {"id": x["id"], "aliases": x.get("aliases", []), "published": x.get("published", "")[:10]}
    out = {n: {"ours": v, "all": [row(x) for x in osv(n)], "open_at_ours": [row(x) for x in osv(n, version=v)]} for n, v in OURS.items()}
    json.dump(out, open(sys.argv[2], "w"), indent=1)
    sys.exit()
pk = [("CARGO","quinn"),("CARGO","quinn-proto"),("CARGO","rustls"),("CARGO","ring"),("CARGO","wtransport"),("CARGO","wgpu"),("CARGO","winit"),("CARGO","uniffi"),("CARGO","jni"),("CARGO","tokio"),("CARGO","slint"),("CARGO","egui"),
("NPM","react-native"),("NPM","uniffi-bindgen-react-native"),("NPM","react-native-nitro-modules"),("NPM","expo"),("NPM","@capacitor/core"),
("PYPI","none")][:-1] + [("MAVEN","androidx.webkit:webkit"),("MAVEN","androidx.javascriptengine:javascriptengine"),("MAVEN","org.jetbrains.compose.runtime:runtime"),("MAVEN","net.java.dev.jna:jna"),("MAVEN","org.chromium.net:cronet-embedded"),("MAVEN","com.squareup.okhttp3:okhttp"),("NUGET","Microsoft.Maui.Controls")]
out = {}
for sysn, name in pk:
    p = get(f"https://api.deps.dev/v3/systems/{sysn}/packages/{q(name,safe='')}")
    vs = p.get("versions", [])
    d = [v for v in vs if v.get("isDefault")] or vs[-1:]
    rec = {"system": sysn, "name": name}
    if d:
        v = d[0]["versionKey"]["version"]; rec["version"]=v; rec["published"]=d[0].get("publishedAt")
        vv = get(f"https://api.deps.dev/v3/systems/{sysn}/packages/{q(name,safe='')}/versions/{q(v,safe='')}")
        rec["licenses"]=vv.get("licenses"); rec["advisories_now"]=[a["id"] for a in vv.get("advisoryKeys",[])]
        rec["projects"]=[r["projectKey"]["id"] for r in vv.get("relatedProjects",[]) if r.get("relationType") in ("SOURCE_REPO","ISSUE_TRACKER")]
    eco = {"CARGO":"crates.io","NPM":"npm","MAVEN":"Maven","NUGET":"NuGet"}[sysn]
    o = get("https://api.osv.dev/v1/query", {"package":{"name":name,"ecosystem":eco}})
    rec["osv_all"] = sorted({x["id"]+" "+x.get("published","")[:10] for x in o.get("vulns",[])})
    out[name]=rec
    print(json.dumps(rec), flush=True)
json.dump(out, open(sys.argv[1],"w"), indent=1)
