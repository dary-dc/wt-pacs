import json,urllib.request,tarfile,io,sys
tok=json.load(urllib.request.urlopen("https://auth.docker.io/token?service=registry.docker.io&scope=repository:library/nginx:pull"))["token"]
H={"Authorization":"Bearer "+tok,"Accept":"application/vnd.oci.image.index.v1+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json, application/vnd.docker.distribution.manifest.list.v2+json"}
def get(p): return urllib.request.urlopen(urllib.request.Request("https://registry-1.docker.io/v2/library/nginx/"+p,headers=H)).read()
idx=json.loads(get("manifests/sha256:c9366b8c560169b101ca0e5422ed063b20779e6454c2326b9c9704225c9b0c08"))
d=[m["digest"] for m in idx["manifests"] if m["platform"].get("architecture")=="amd64" and m["platform"]["os"]=="linux"][0]
man=json.loads(get("manifests/"+d))
names=set()
for l in man["layers"]:
    t=tarfile.open(fileobj=io.BytesIO(get("blobs/"+l["digest"])),mode="r:gz")
    names|={m.name for m in t.getmembers()}
for f in ["usr/bin/envsubst","bin/busybox","usr/bin/wget","bin/sh","bin/sed","bin/grep","usr/bin/sha256sum","usr/bin/install","usr/bin/find","usr/sbin/nginx","etc/nginx/conf.d/default.conf","usr/bin/curl"]:
    print(f, f in names)
print("modules:",sorted(n for n in names if n.startswith("usr/lib/nginx/modules/"))[:5])
