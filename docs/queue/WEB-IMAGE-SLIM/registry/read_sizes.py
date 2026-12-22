import json,subprocess,sys
tok=sys.argv[1]
def get(ref,acc):
    return json.loads(subprocess.run(["curl","-sL","-H","Authorization: Bearer "+tok,"-H","Accept: "+acc,"https://registry-1.docker.io/v2/library/nginx/"+ref],capture_output=True,text=True).stdout)
IDX="application/vnd.oci.image.index.v1+json"; MAN="application/vnd.oci.image.manifest.v1+json"
for name,d in [("alpine (parent)","sha256:5616878291a2eed594aee8db4dade5878cf7edcb475e59193904b198d9b830de"),("alpine-slim (fix)","sha256:c9366b8c560169b101ca0e5422ed063b20779e6454c2326b9c9704225c9b0c08")]:
    idx=get("manifests/"+d,IDX)
    for m in idx["manifests"]:
        p=m["platform"]
        if p["os"]!="linux" or p["architecture"] not in("amd64","arm64"): continue
        man=get("manifests/"+m["digest"],MAN)
        layers=[l["size"] for l in man["layers"]]
        cfg=get("blobs/"+man["config"]["digest"],"*/*")
        env=[e for e in cfg["config"]["Env"] if e.startswith("NGINX_VERSION")]
        hist=" ".join(h.get("created_by","") for h in cfg.get("history",[]))
        print(name,p["architecture"],m["digest"],"layers",len(layers),"compressed B",sum(layers),env,"envsubst" in hist, "curl" in hist)
        open(f"{name.split()[0]}-{p['architecture']}.json","w").write(json.dumps({"index":d,"manifest":m["digest"],"layers":man["layers"],"env":env},indent=1))
