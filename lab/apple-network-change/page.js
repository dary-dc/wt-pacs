// One round in Safari: three frames, then asks at a pace across the driver's cut. docs/transport/evidence/apple-network-change.md §Protocol
const params = new URLSearchParams(location.search);
const arm = params.get("arm"), quiet = params.has("quiet");
const MODULES = { wt: "/client/transport/ts/dist/session.js", ws: "/client/transport/ts/dist/ws-session.js" };
const BEFORE = 3, AFTER = 3, PACE_MS = 500, WATCH_MS = 25_000, QUIET_AFTER_RESTORE_MS = 1_000;
const out = { arm, quiet, ua: navigator.userAgent, frames: [], online: [] };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
for (const kind of ["online", "offline"]) addEventListener(kind, () => out.online.push({ kind, at: Date.now() }));

async function ask(session, hashes, i) {
  const asked = Date.now();
  try {
    const f = await session.requestFrame(i);
    const exact = hex(await crypto.subtle.digest("SHA-256", f.bytes)) === hashes[i];
    out.frames.push({ frame: i, asked, at: Date.now(), exact });
    return exact;
  } catch (e) {
    out.frames.push({ frame: i, asked, at: Date.now(), error: `${e.name}: ${e.message}` });
    return false;
  }
}

async function round() {
  if (!Object.hasOwn(MODULES, arm)) throw new Error(`arm ${JSON.stringify(arm)}: wt or ws`);
  const [transport, hashes] = await Promise.all(["run/transport.json", "run/hashes.json"].map((f) => fetch(f).then((r) => r.json())));
  const { TransportSession } = await import(MODULES[arm]);
  const session = await TransportSession.connect(transport.wt_url, "", { dialMs: 10_000 });
  session.transport?.closed?.then(
    (info) => { out.closed = { at: Date.now(), how: JSON.stringify(info ?? null) }; },
    (e) => { out.closed = { at: Date.now(), how: `${e?.name}: ${e?.message}` }; },
  );
  let i = 0;
  while (i < BEFORE) if (!(await ask(session, hashes, i++))) return;
  globalThis.armed = Date.now();
  if (quiet) {
    while (!globalThis.restoredAt) await sleep(50);
    await sleep(QUIET_AFTER_RESTORE_MS);
  } else while (!globalThis.cutAt) await sleep(50);
  let served = 0;
  while (served < AFTER) {
    if (await ask(session, hashes, i++)) { served++; await sleep(PACE_MS); continue; }
    // The ask failed: watch for Safari's own close, then try the same session once after the address is back.
    while (!out.closed && Date.now() < globalThis.cutAt + WATCH_MS) await sleep(100);
    if (!out.closed) await ask(session, hashes, i++);
    break;
  }
  session.close();
}

round().catch((e) => { out.error = `${e.name}: ${e.message}`; }).finally(() => {
  out.cutAt = globalThis.cutAt ?? null;
  globalThis.roundResult = JSON.stringify(out);
  document.getElementById("out").textContent = JSON.stringify(out, null, 1);
});
