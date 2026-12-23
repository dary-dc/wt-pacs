// Appended before the final console.log of client/transport/downloader.test.mjs (a scratch copy in that directory), run with node.
async function probe(label, quic, tcp, connection) {
  idb.clear();
  const scope = new EventTarget();
  Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 2, connection }, configurable: true });
  const quietScope = globalThis.addEventListener;
  globalThis.addEventListener = scope.addEventListener.bind(scope);
  globalThis.__scope = scope;
  const w = await carriersWorld(`probe-${label}`, quic, tcp, { stallMs: 20, redialMs: 1, tries: 3 });
  globalThis.addEventListener = quietScope;
  const heard = posted.filter((m) => m.kind === "carrier").map((m) => m.overWebSocket).join("/");
  console.log(`PROBE ${label}: dials ${w.dials} frame=${posted.some((m) => m.kind === "frame")} carrier=${heard}`);
}
const net = () => Object.assign(new EventTarget(), { type: "wifi" });
{ const n = net(); await probe("two-changes", async (k) => (k === 1 && setTimeout(() => { n.type = "cellular"; n.dispatchEvent(new Event("change")); n.type = "wifi"; n.dispatchEvent(new Event("change")); }, 5), false), async () => true, n); }
{ const n = net(); await probe("change-during-dial", async (k) => { if (k === 1) { n.type = "cellular"; n.dispatchEvent(new Event("change")); } return false; }, async () => true, n); }
await probe("safari-offline-during-dial", async (k) => { if (k === 1) globalThis.__scope.dispatchEvent(new Event("offline")); return false; }, async () => true, undefined);
await probe("safari-no-event", async () => false, async () => true, undefined);
await probe("offline-no-online", async (k) => (k === 1 ? (setTimeout(() => globalThis.__scope.dispatchEvent(new Event("offline")), 5), false) : unreached()), () => Promise.reject(new Error("Failed to fetch dynamically imported module")), undefined);
await probe("offline-then-back", async (k) => (k === 1 ? (setTimeout(() => globalThis.__scope.dispatchEvent(new Event("offline")), 5), false) : k === 2 ? unreached() : true), () => Promise.reject(new Error("Failed to fetch dynamically imported module")), undefined);
