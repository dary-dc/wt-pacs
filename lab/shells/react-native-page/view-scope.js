// What a browser's worker scope gives view-worker.js and a worklets runtime lacks, and the downloader's port over the
// native core. Runs on the worker runtime. docs/app/evidence/react-native-runs-the-page.md §10
const POLL_MS = 10;

/** Every global supplied here is named in `missing`, so the rows say what the runtime lacked. */
export function install(core, run, meta, toPage, thread) {
  const missing = [];
  if (typeof performance.timeOrigin !== "number") {
    missing.push("performance.timeOrigin");
    performance.timeOrigin = Date.now() - performance.now();
  }
  if (typeof structuredClone !== "function") {
    missing.push("structuredClone");
    globalThis.structuredClone = (v) => JSON.parse(JSON.stringify(v));
  }
  if (typeof Promise.withResolvers !== "function") missing.push("Promise.withResolvers (not supplied)");
  globalThis.onmessage = null;
  globalThis.postMessage = toPage;
  globalThis.scope = {
    core,
    run,
    meta,
    missing,
    thread,
    indexOf: new Map(),
    deliveries: {},
    checks: [],
    deliver(m) {
      if (m.kind === "connect") m = { ...m, port: downloaderPort(this) };
      if (m.kind === "scope") return void toPage({ kind: "scope", missing, thread, checks: this.checks, deliveries: this.deliveries, loaded: this.loaded });
      globalThis.onmessage({ data: m });
    },
  };
}

const parse = (text) => {
  const a = JSON.parse(text);
  if (a?.error) throw new Error(a.error);
  return a;
};

/** The downloader's side of the consumer's port: the native session asked and its decoded frames handed on, by reference. */
function downloaderPort(scope) {
  const { core, run, meta } = scope;
  let open = true;
  let order = [];
  const port = {
    onmessage: null,
    postMessage(m) {
      if (m.kind === "want") order = m.indices;
      if (m.kind === "ask") order = [m.index, ...order.filter((i) => i !== m.index)];
      if ((m.kind === "want" || m.kind === "ask") && run.mutant !== "want") parse(core.want(JSON.stringify(order)));
      if (m.kind === "telemetry") send({ kind: "telemetry", link: null, arrivals: null, mediaReads: null, boot: null });
      if (m.kind === "close") {
        open = false;
        send({ kind: "closed" });
      }
    },
    terminate() {
      open = false;
    },
  };
  const send = (data) => port.onmessage?.({ data });
  const pump = () => {
    if (!open) return;
    for (const e of parse(core.events(0))) {
      if (e.frame === undefined) continue;
      if (e.reason) {
        send({ kind: "failed", index: e.frame, reason: e.reason });
        continue;
      }
      scope.deliveries[e.frame] = (scope.deliveries[e.frame] ?? 0) + 1;
      const pixels = core.frame(e.frame);
      scope.indexOf.set(pixels, e.frame);
      send({
        kind: "frame",
        index: e.frame,
        pixels,
        width: meta.width,
        height: meta.height,
        bits: meta.bitsStored,
        components: meta.channels ?? 1,
        signed: Boolean(meta.signed),
        exact: e.exact,
        min: e.min,
        max: e.max,
        route: "htj2k",
        stamps: {},
      });
    }
    setTimeout(pump, POLL_MS);
  };
  parse(core.open(run.url, run.cert, JSON.stringify(meta), run.mutant ?? ""));
  setTimeout(() => {
    send({ kind: "started" });
    pump();
  });
  return port;
}
