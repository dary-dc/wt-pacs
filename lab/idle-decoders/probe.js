// Evaluated in every target before its own scripts: docs/client/evidence/idle-decoders.md §Protocol.
(() => {
  if (globalThis.__idle) return;
  const P = (globalThis.__idle = { shown: [], keys: [], clicks: [], decodes: [], progress: null });
  const memories = new Set();
  const Memory = WebAssembly.Memory;
  const keep = (instance) => Object.values(instance.exports).forEach((x) => x instanceof Memory && memories.add(x));
  WebAssembly.Memory = new Proxy(Memory, { construct: (t, a, nt) => { const m = Reflect.construct(t, a, nt); memories.add(m); return m; } });
  const instantiate = WebAssembly.instantiate;
  WebAssembly.instantiate = async (...a) => { const r = await instantiate(...a); keep(r.instance ?? r); return r; };
  const streaming = WebAssembly.instantiateStreaming;
  if (streaming) WebAssembly.instantiateStreaming = async (...a) => { const r = await streaming(...a); keep(r.instance); return r; };
  // Epoch ms, so the page's and the workers' times compare.
  const at = () => performance.timeOrigin + performance.now();
  if (globalThis.DedicatedWorkerGlobalScope) {
    addEventListener("message", (e) => e.data?.kind === "decode" && P.decodes.push([e.data.index, at()]));
    addEventListener("message", (e) => e.data?.kind === "init" && (P.codec = e.data.decoder?.codec ?? "htj2k"));
  } else {
    addEventListener("keydown", (e) => P.keys.push([e.key, at()]), true);
    addEventListener("click", (e) => P.clicks.push([e.target.id, at()]), true);
    const Worker0 = Worker;
    globalThis.Worker = new Proxy(Worker0, {
      construct: (t, a, nt) => {
        const w = Reflect.construct(t, a, nt);
        w.addEventListener("message", ({ data }) => {
          if (data?.kind !== "event") return;
          if (data.type === "shown") P.shown.push([data.i, at(), data.quality]);
          if (data.type === "progress") P.progress = { have: data.have, total: data.total };
        });
        return w;
      },
    });
  }
  P.snap = () => JSON.stringify({ ...P, wasm: [...memories].map((m) => m.buffer.byteLength) });
})();
