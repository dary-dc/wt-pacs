"""Opens the migration page on the phone (the page server and the host's 4434 server already up, as cell-a.sh starts them) and reports
whether it dialled, and a bare dial to the transport file's wt_url and to the same name on :4433. Written 2026-12-21 to find
why arm A's tries 2 and 3 never dialled."""
import sys, time, json
sys.path.insert(0, "/home/dardev/phone-round-2026-12/wt-migration-official/lab/phone")
import devtools, subprocess, urllib.request
ADB = "/home/dardev/opt/platform-tools/adb"
url = "http://localhost:8792/lab/session-survival/index.html?variant=built&fill=64&pace=937"
subprocess.run([ADB, "forward", "tcp:9222", "localabstract:chrome_devtools_remote"], check=True, stdout=subprocess.DEVNULL)
subprocess.run([ADB, "shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", f"'{url}'", "com.android.chrome"], check=True, stdout=subprocess.DEVNULL)
t = None
for _ in range(60):
    for x in json.load(urllib.request.urlopen("http://127.0.0.1:9222/json/list", timeout=10)):
        if x.get("type") == "page" and x.get("url") == url: t = x
    if t: break
    time.sleep(0.3)
p = devtools.Page(t["webSocketDebuggerUrl"])
time.sleep(15)
expr = """(globalThis.__probe = "running", (async () => {
 const out = {ready: !!globalThis.__wtpacsReady, conn: navigator.connection && navigator.connection.type};
 try { const c = await (await fetch('/wt/dev-transport.json')).json(); out.cfg = c.wt_url ? 'has wt_url' : c;
   for (const u of [c.wt_url, c.wt_url.replace(':4434/', ':4433/')]) {
     const wt = new WebTransport(u);
     out[u.includes(':4433') ? 'release4433' : 'mig4434'] = await Promise.race([wt.ready.then(() => 'ready', e => String(e)), new Promise(r => setTimeout(() => r('timeout 6s'), 6000))]);
     try { wt.close(); } catch {} }
 } catch (e) { out.err = String(e); }
 try { await import('/client/transport/consumer.js'); out.import = 'ok'; } catch (e) { out.import = String(e); }
 globalThis.__probe = JSON.stringify(out); })(), "started")"""
for _ in range(50):
    try:
        devtools.evaluate(p, expr); time.sleep(16); print(devtools.evaluate(p, 'globalThis.__probe')); break
    except RuntimeError as e:
        if "execution context" not in str(e): raise
        time.sleep(0.2)
