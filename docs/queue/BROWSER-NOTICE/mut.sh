#!/usr/bin/env bash
# Each mutant of the notice must fail screen.test.mjs.
cd /home/user/wt-pacs
mut() { # file, old, new, name
  cp "$1" "$1.orig"; python3 -c "import sys;p,o,n=sys.argv[1:4];s=open(p).read();assert o in s,o;open(p,'w').write(s.replace(o,n,1))" "$1" "$2" "$3"
  if node client/viewer/screen.test.mjs >/dev/null 2>&1 && node client/viewer/telemetry.test.mjs >/dev/null 2>&1; then echo "SURVIVED $4"; else echo "killed $4"; fi
  mv "$1.orig" "$1"
}
mut client/viewer/screen.js 'if (engine === "chromium") return null;' '' "chromium gets a notice"
mut client/viewer/screen.js 'system === "ios" ?' 'false ?' "iOS told to install Chrome"
mut client/viewer/telemetry.js 'named === "macos" && maxTouchPoints > 1' 'false' "iPad desktop taken for a Mac"
mut client/viewer/screen.js 'try { storage.setItem(NOTICE_CLOSED, "1"); } catch {}' '' "close not remembered"
mut client/viewer/screen.js 'notice.hidden = true;' '' "close does not hide"
mut client/viewer/screen.js 'catch { return false; }' 'catch { return true; }' "throwing storage hides it"
mut client/viewer/screen.js 'doc.body.prepend(notice);' '' "notice not placed"
mut client/viewer/telemetry.js '["chromium", /Chrom(?:e|ium)\/(\d+)/]' '["chromium", /Chromium\/(\d+)/]' "Chrome not seen as Chromium"
