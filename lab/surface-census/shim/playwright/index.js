// Coverage shim: the real playwright, with every Chromium launch watched over raw CDP (pages and workers, nested).
const real = require(require.resolve("playwright", { paths: (process.env.REAL_NODE_PATH || "").split(":") }));
const fs = require("fs");
const OUT = process.env.COV_OUT;
let seq = 0;
async function watch(port) {
  let info;
  for (let i = 0; i < 100; i++) { try { info = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); break; } catch { await new Promise(r => setTimeout(r, 50)); } }
  const ws = new WebSocket(info.webSocketDebuggerUrl);
  await new Promise(r => ws.onopen = r);
  let id = 0; const pending = new Map(); const sessions = new Map(); const acc = {};
  const send = (method, params = {}, sessionId) => new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
  const take = async (sid) => {
    const r = await send("Profiler.takePreciseCoverage", {}, sid);
    for (const s of r?.result?.result || []) {
      if (!s.url) continue;
      const u = acc[s.url] ||= {};
      for (const f of s.functions) for (const rg of f.ranges) { const k = `${rg.startOffset}:${rg.endOffset}:${f.functionName}`; u[k] = (u[k] || 0) + rg.count; }
    }
  };
  ws.onmessage = async (e) => {
    const m = JSON.parse(e.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); return; }
    if (m.method === "Target.attachedToTarget") {
      const sid = m.params.sessionId; const t = m.params.targetInfo.type;
      sessions.set(sid, t);
      send("Target.setAutoAttach", { autoAttach: true, waitForDebuggerOnStart: true, flatten: true }, sid);
      await send("Profiler.enable", {}, sid);
      await send("Profiler.startPreciseCoverage", { callCount: true, detailed: true }, sid);
      send("Runtime.runIfWaitingForDebugger", {}, sid);
    }
    if (m.method === "Target.detachedFromTarget") sessions.delete(m.params.sessionId);
  };
  await send("Target.setAutoAttach", { autoAttach: true, waitForDebuggerOnStart: true, flatten: true });
  const timer = setInterval(() => { for (const sid of sessions.keys()) take(sid).catch(() => {}); }, 250);
  return async () => { clearInterval(timer); await Promise.all([...sessions.keys()].map(sid => take(sid).catch(() => {}))); fs.writeFileSync(`${OUT}/${process.pid}-${seq++}.json`, JSON.stringify(acc)); ws.close(); };
}
const launch = real.chromium.launch.bind(real.chromium);
real.chromium.launch = async (opts = {}) => {
  const port = 9300 + Math.floor(Math.random() * 600);
  const b = await launch({ ...opts, args: [...(opts.args || []), `--remote-debugging-port=${port}`, ...(process.env.WS ? ["--ignore-certificate-errors"] : [])] });
  const stop = await watch(port);
  const close = b.close.bind(b);
  b.close = async (...a) => { await stop(); return close(...a); };
  return b;
};
module.exports = real;
