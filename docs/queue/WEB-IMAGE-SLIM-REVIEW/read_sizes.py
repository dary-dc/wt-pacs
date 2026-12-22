import json,sys,subprocess,urllib.request
tok=json.load(urllib.request.urlopen("https://auth.docker.io/token?service=registry.docker.io&scope=repository:library/nginx:pull"))["token"]
A="application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json"
def get(ref):
    r=urllib.request.Request(f"https://registry-1.docker.io/v2/library/nginx/manifests/{ref}",headers={"Authorization":"Bearer "+tok,"Accept":A})
    return json.load(urllib.request.urlopen(r))
out={}
for name,d in [("parent","sha256:5616878291a2eed594aee8db4dade5878cf7edcb475e59193904b198d9b830de"),("fix","sha256:c9366b8c560169b101ca0e5422ed063b20779e6454c2326b9c9704225c9b0c08")]:
    idx=get(d)
    for m in idx["manifests"]:
        p=m.get("platform",{})
        if p.get("os")!="linux" or p.get("architecture") not in("amd64","arm64") or p.get("variant") not in (None,"v8"): continue
        man=get(m["digest"])
        ls=[l["digest"] for l in man["layers"]]
        out[(name,p["architecture"])]=ls
        print(name,p["architecture"],len(ls),"layers",sum(l["size"] for l in man["layers"]))
for a in("amd64","arm64"):
    P,F=out[("parent",a)],out[("fix",a)]
    print(a,"fix layers are parent's prefix:",P[:len(F)]==F, "extra:",len(P)-len(F))
