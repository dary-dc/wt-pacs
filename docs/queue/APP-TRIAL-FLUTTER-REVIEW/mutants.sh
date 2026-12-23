#!/usr/bin/env bash
# Each mutant breaks one pass condition in a copy of the run's Android 1-change visit; verdict.mjs must fail it.
#   mutants.sh REPO ANDROID_ARTIFACT_DIR SCRATCH
set -u
repo=$1 art=$2 scratch=$3
mutate() {
  local name=$1 code=$2 m=$scratch/m/$1
  rm -rf "$scratch/m" && mkdir -p "$m" && cp -r "$art/1-change" "$m/"
  (cd "$m/1-change" && python3 -c "$code")
  local row; row=$(node "$repo/lab/flutter-app/verdict.mjs" "$m" android)
  python3 -c "import json,sys; r=json.loads(sys.argv[2]); print(sys.argv[1], 'killed' if not r['pass'] else 'SURVIVED')" "$name" "$row"
}
flip='import sys; f=open(sys.argv[1] if len(sys.argv)>1 else "{}","r+b"); f.seek(4*(480*960+480)); b=f.read(1); f.seek(-1,1); f.write(bytes([b[0]^1]))'
mutate first-paint "${flip/\{\}/first.rgba}"
mutate jump-paint "${flip/\{\}/jump.rgba}"
mutate scroll-paint "${flip/\{\}/scroll.rgba}"
mutate first-inexact 'import json; r=json.load(open("change.json")); [s.update(exact=False) for s in r["shown"] if s["i"]==0]; json.dump(r,open("change.json","w"))'
mutate fill-short 'import json; r=json.load(open("change.json")); [s["seen"].update(exact=s["seen"]["exact"]-1) for s in r["steps"] if s["name"]=="fill"]; json.dump(r,open("change.json","w"))'
mutate jump-wrong-frame 'import json; r=json.load(open("change.json")); [s.update(i=s["i"]+1) for s in r["steps"] if s["name"]=="jump"]; json.dump(r,open("change.json","w"))'
mutate scroll-not-exact 'import json; r=json.load(open("change.json")); [s["lastShown"].update(exact=False) for s in r["steps"] if s["name"]=="scroll"]; json.dump(r,open("change.json","w"))'
mutate samples-changed 'f=open("first.samples","r+b"); f.seek(2*(800*1142+571)+1); b=f.read(1); f.seek(-1,1); f.write(bytes([b[0]^0x04]))'
mutate screen-differs 'import os; os.remove("screen.png")'
mutate frame-missing 'import json; r=json.load(open("change.json")); r["missing"]=[5]; json.dump(r,open("change.json","w"))'
mutate error-logged 'import json; r=json.load(open("change.json")); r["errors"]=["session ended"]; json.dump(r,open("change.json","w"))'
