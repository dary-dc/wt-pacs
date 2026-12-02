cd /home/user/mut
tmp=$(mktemp)
mutate() { cp "$2" "$tmp"; python3 -c "import sys;p,o,n=sys.argv[1:];s=open(p).read();assert s.count(o)==1,('count',s.count(o));open(p,'w').write(s.replace(o,n))" "$2" "$3" "$4" || { echo "NOAPPLY $1"; return; }
  if timeout 300 node "$5" >/dev/null 2>&1; then echo "SURVIVED $1"; else echo "KILLED $1"; fi; cp "$tmp" "$2"; }
V=client/view/controller.js; VT=client/view/controller.test.mjs
mutate "cache reads timed as wire" $V 'if (s.cacheRead) this.#fromCache += 1;
    else if' 'if (s.cacheRead) this.#fromCache += 1;
    if' $VT
mutate "paint time not summed" $V 'if (this.lastPaint?.ms !== undefined) this.#time("paint", this.lastPaint.ms);' '' $VT
mutate "decode time not summed" $V 'if (s.decodeEnd) this.#time("decode", s.decodeEnd - s.decodeStart);' '' $VT
mutate "decoded ahead ignores direction" $V 'const step = this.#lastStep || 1;' 'const step = 1;' $VT
D=client/transport/downloader.js; DT=client/transport/downloader.test.mjs
mutate "lastByteAt not moved by kept-ahead frames" $D '  const since = lastByteAt;
  lastByteAt = now();' '  const since = lastByteAt;' $DT
