// Appended before the final console.log of client/transport/downloader.test.mjs (a scratch copy), run with node.
for (const event of ["change", "offline"]) {
  idb.clear();
  const network = event === "change" ? Object.assign(new EventTarget(), { type: "wifi" }) : undefined;
  const scope = new EventTarget();
  Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 2, connection: network }, configurable: true });
  const quietScope = globalThis.addEventListener;
  globalThis.addEventListener = scope.addEventListener.bind(scope);
  const fire = (type) => { if (network) network.type = type; (network ?? scope).dispatchEvent(new Event(event)); };
  // Dial 1: a switch during the session; dial 2 (the re-dial): a second switch during its dial; both sessions silent.
  const w = await carriersWorld(`redial-probe-${event}`, async (n) => (n === 1 ? setTimeout(() => fire("cellular"), 5) : n === 2 && fire("wifi"), false), async () => true, { stallMs: 20, redialMs: 1, tries: 4 });
  for (let n = 0; n < 100 && !w.dials.includes("tcp"); n++) await new Promise((r) => setTimeout(r, 10));
  globalThis.addEventListener = quietScope;
  console.log(`PROBE ${event} during the re-dial: dials ${w.dials} frame=${posted.some((m) => m.kind === "frame")}`);
}
