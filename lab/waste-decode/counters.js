// Evaluated in every target before its own scripts: docs/queue/WASTE-DECODE/page.md §Method on claude/work-ledger.
(() => {
  if (globalThis.__waste) return;
  const W = (globalThis.__waste = { href: String(location.href), copies: {}, buffers: { n: 0, bytes: 0 }, gl: {}, sent: {}, got: {}, workers: { made: 0, ended: 0 }, shown: [], progress: null });
  const memories = new Set();
  const inWasm = (b) => [...memories].some((m) => m.buffer === b);
  const add = (o, k, bytes = 0) => {
    const e = (o[k] ??= { n: 0, bytes: 0 });
    e.n += 1;
    e.bytes += bytes;
  };

  const Memory = WebAssembly.Memory;
  WebAssembly.Memory = new Proxy(Memory, { construct: (t, a, nt) => { const m = Reflect.construct(t, a, nt); memories.add(m); return m; } });
  const keep = (instance) => Object.values(instance.exports).forEach((x) => x instanceof Memory && memories.add(x));
  const instantiate = WebAssembly.instantiate;
  WebAssembly.instantiate = async (...a) => { const r = await instantiate(...a); keep(r.instance ?? r); return r; };
  const streaming = WebAssembly.instantiateStreaming;
  if (streaming) WebAssembly.instantiateStreaming = async (...a) => { const r = await streaming(...a); keep(r.instance); return r; };
  const Instance = WebAssembly.Instance;
  WebAssembly.Instance = new Proxy(Instance, { construct: (t, a, nt) => { const i = Reflect.construct(t, a, nt); keep(i); return i; } });

  const AB = ArrayBuffer;
  globalThis.ArrayBuffer = new Proxy(AB, { construct: (t, a, nt) => { const b = Reflect.construct(t, a, nt); if (b.byteLength >= 65536) add(W, "buffers", b.byteLength); return b; } });

  const TA = Object.getPrototypeOf(Uint8Array.prototype);
  const set = TA.set;
  TA.set = function (src, offset) {
    const bytes = src?.byteLength ?? (src?.length ?? 0) * this.BYTES_PER_ELEMENT;
    if (bytes >= 4096) add(W.copies, `${inWasm(this.buffer) ? "wasm" : "js"}<-${src.buffer && inWasm(src.buffer) ? "wasm" : "js"}`, bytes);
    return set.call(this, src, offset);
  };

  const GL = globalThis.WebGL2RenderingContext?.prototype;
  if (GL) {
    const wrap = (name, key) => {
      const f = GL[name];
      GL[name] = function (...a) { add(W.gl, key(a)); return f.apply(this, a); };
    };
    wrap("texStorage2D", (a) => `texStorage2D ${a[3]}x${a[4]}`);
    wrap("texSubImage2D", (a) => `texSubImage2D ${a[4]}x${a[5]}`);
    wrap("createTexture", () => "createTexture");
    wrap("deleteTexture", (a) => (a[0] ? "deleteTexture" : "deleteTexture null"));
    wrap("drawArrays", (a) => `drawArrays ${a[0] === 5 ? "strip" : "triangles"}`);
    wrap("readPixels", (a) => `readPixels ${a[2]}x${a[3]}`);
  }

  const transferred = (list) => (Array.isArray(list) ? list : list?.transfer ?? []).reduce((s, x) => s + (x?.byteLength ?? 0), 0);
  const counted = (post) => function (data, list) { add(W.sent, String(data?.kind ?? typeof data), transferred(list)); return post.call(this, data, list); };
  for (const proto of [globalThis.Worker?.prototype, globalThis.MessagePort?.prototype]) if (proto) proto.postMessage = counted(proto.postMessage);
  if (globalThis.DedicatedWorkerGlobalScope) globalThis.postMessage = counted(globalThis.postMessage);
  if (globalThis.DedicatedWorkerGlobalScope) {
    addEventListener("message", (e) => {
      add(W.got, String(e.data?.kind ?? typeof e.data));
      if (e.data?.kind === "decode") (W.decodes ??= []).push([e.data.index, Math.round(performance.timeOrigin + performance.now())]);
    });
  }

  if (globalThis.Worker) {
    const Worker0 = Worker;
    globalThis.Worker = new Proxy(Worker0, {
      construct: (t, a, nt) => {
        const w = Reflect.construct(t, a, nt);
        W.workers.made += 1;
        if (!globalThis.DedicatedWorkerGlobalScope) {
          if (String(a[0]).includes("view-worker")) W.view = w;
          w.addEventListener("message", (e) => {
            const { data } = e;
            if (data?.kind === "reply" && asked.has(data.id)) return void (e.stopImmediatePropagation(), asked.get(data.id)(data), asked.delete(data.id));
            if (data?.kind !== "event") return;
            if (data.type === "shown") W.shown.push(data.i);
            if (data.type === "progress") W.progress = { have: data.have, total: data.total };
          });
        }
        return w;
      },
    });
    const terminate = Worker0.prototype.terminate;
    Worker0.prototype.terminate = function () { W.workers.ended += 1; return terminate.call(this); };
  }

  const asked = new Map();
  /** The view worker's own answer to `kind` (`strip`, `telemetry`), asked now, under an id the page's view never uses. */
  W.ask = (kind) => new Promise((resolve) => {
    const id = `lab-${asked.size}-${Math.random()}`;
    asked.set(id, ({ value, error }) => resolve(error ? { error } : value));
    W.view.postMessage({ kind, id });
  });
  W.snap = () => JSON.stringify({ ...W, wasm: [...memories].map((m) => m.buffer.byteLength) });
})();
