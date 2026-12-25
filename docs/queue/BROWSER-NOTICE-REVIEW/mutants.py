import subprocess,sys
M=[("client/viewer/screen.js",'if (engine === "chromium") return null;','if (engine !== "webkit") return null;'),
("client/viewer/screen.js",'system === "ios" ?','false ?'),
("client/viewer/telemetry.js",'maxTouchPoints > 1 ? "ios"','maxTouchPoints > 99 ? "ios"'),
("client/viewer/screen.js",'=== "1"; } catch { return false; }','=== "x"; } catch { return false; }'),
("client/viewer/screen.js",'try { storage.setItem(NOTICE_CLOSED, "1"); } catch {}',''),
("client/viewer/screen.js",'try { storage.setItem(NOTICE_CLOSED, "1"); } catch {}','storage.setItem(NOTICE_CLOSED, "1");'),
("client/viewer/screen.js",'catch { return false; }','catch { return true; }'),
("client/viewer/screen.js",'notice.hidden = true;',''),
("client/viewer/screen.js",'close.setAttribute("aria-label", "Close");',''),
("client/viewer/telemetry.js",'?? userAgent.match(/Version\\/(\\d+)/)?.[1]',''),
("client/viewer/telemetry.js",'|| system === "ios",',','),
("client/viewer/screen.js",'doc.body.prepend(notice);','doc.body.first = null;'),
]
for i,(f,a,b) in enumerate(M):
  s=open(f).read(); assert s.count(a)==1,(i,a)
  open(f,'w').write(s.replace(a,b))
  r1=subprocess.run(["node",'client/viewer/screen.test.mjs'],capture_output=True).returncode
  r2=subprocess.run(["node","--test",'client/viewer/telemetry.test.mjs'],capture_output=True).returncode
  open(f,'w').write(s)
  print(i+1,"killed" if (r1 or r2) else "SURVIVED", f, a[:50])
