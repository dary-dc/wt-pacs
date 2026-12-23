// One round: three frames, then asks at a pace across the driver's cut, or none until after it. docs/transport/evidence/short-drops.md §Protocol
const params = new URLSearchParams(location.search);
const arm = params.get("arm"), quiet = params.has("quiet");
const MODULES = { wt: "/client/transport/ts/dist/session.js", ws: "/client/transport/ts/dist/ws-session.js" };
const BEFORE = 3, AFTER = 3, PACE_MS = 500, WATCH_MS = 25_000, QUIET_AFTER_RESTORE_MS = 1_000, FETCH_TIMEOUT_MS = 15_000;
const out = { arm, quiet, ua: navigator.userAgent, frames: [], online: [] };
// The driver and the page meet on the root element's data attributes: a Firefox WebDriver script's globals did not reach the page.
const mark = document.documentElement.dataset;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
for (const kind of ["online", "offline"]) addEventListener(kind, () => out.online.push({ kind, at: Date.now() }));

/** HTTP/3 `fetch` as a session: each ask its own request; nothing to close. */
function fetchSession(origin) {
  return {
    async requestFrame(i) {
      const url = `${origin}/${String(i).padStart(3, "0")}.htj2k?r=${Date.now()}`;
      const r = await fetch(url, { cache: "no-store", signal: AbortSignal.timeout(FETCH_TIMEOUT_MS) });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const bytes = await r.arrayBuffer();
      const t = performance.getEntriesByName(url).at(-1);
      return { bytes, proto: t?.nextHopProtocol ?? null, connectMs: t ? Math.round(t.connectEnd - t.connectStart) : null };
    },
    close() {},
  };
}

async function ask(session, hashes, i) {
  const asked = Date.now();
  try {
    const f = await session.requestFrame(i);
    const exact = hex(await crypto.subtle.digest("SHA-256", f.bytes)) === hashes[i];
    out.frames.push({ frame: i, asked, at: Date.now(), exact, ...(f.proto !== undefined && { proto: f.proto, connectMs: f.connectMs }) });
    return exact;
  } catch (e) {
    out.frames.push({ frame: i, asked, at: Date.now(), error: `${e.name}: ${e.message}` });
    return false;
  }
}

async function open(transport) {
  if (arm === "h3") return fetchSession(transport.h3_origin);
  if (!Object.hasOwn(MODULES, arm)) throw new Error(`arm ${JSON.stringify(arm)}: wt, ws or h3`);
  const { TransportSession } = await import(MODULES[arm]);
  const session = await TransportSession.connect(transport.wt_url, "", { dialMs: 10_000 });
  session.transport?.closed?.then(
    (info) => { out.closed = { at: Date.now(), how: JSON.stringify(info ?? null) }; },
    (e) => { out.closed = { at: Date.now(), how: `${e?.name}: ${e?.message}` }; },
  );
  return session;
}

async function round() {
  const [transport, hashes] = await Promise.all(["run/transport.json", "run/hashes.json"].map((f) => fetch(f).then((r) => r.json())));
  const session = await open(transport);
  let i = 0;
  while (i < BEFORE) if (!(await ask(session, hashes, i++))) return;
  mark.armed = Date.now();
  if (quiet) {
    while (!mark.restoredAt) await sleep(50);
    await sleep(QUIET_AFTER_RESTORE_MS);
  } else while (!mark.cutAt) await sleep(50);
  let served = 0;
  while (served < AFTER) {
    if (await ask(session, hashes, i++)) { served++; await sleep(PACE_MS); continue; }
    // The ask failed: watch for the browser's own close, then try the same session once after the path is back;
    // `fetch` has no close to watch, so it tries once the path is back.
    while (!out.closed && !(arm === "h3" && mark.restoredAt) && Date.now() < Number(mark.cutAt) + WATCH_MS) await sleep(100);
    if (!out.closed) await ask(session, hashes, i++);
    break;
  }
  session.close();
}

round().catch((e) => { out.error = `${e.name}: ${e.message}`; }).finally(() => {
  out.cutAt = mark.cutAt ? Number(mark.cutAt) : null;
  mark.roundResult = JSON.stringify(out);
  document.getElementById("out").textContent = JSON.stringify(out, null, 1);
});
