// Counts, in whatever global it runs in (page or worker), before any product script: messages posted, copies of 4 KiB
// or more, timers set and fired, OPFS and fetch calls; each by the product function that made it. Read back as `__waste`.
(() => {
  if (globalThis.__waste) return;
  const W = (globalThis.__waste = { msg: {}, copy: {}, timerSet: {}, timerFired: {}, opfs: {}, fetch: {}, events: {}, progress: null });
  const add = (o, k, bytes = 0) => { const e = (o[k] ??= [0, 0]); e[0] += 1; e[1] += bytes; };
  /** The first product frame on the stack, as `file:line fn`. */
  const site = () => {
    for (const line of new Error().stack.split("\n").slice(2)) {
      const m = /at (?:(\S+) \()?.*?\/(client\/[^:)]+):(\d+):\d+\)?$/.exec(line.trim());
      if (m && !m[2].includes("waste-client")) return `${m[2]}:${m[3]} ${m[1] ?? ""}`.trim();
    }
    return "other";
  };
  const transferred = (t) => (Array.isArray(t) ? t : t?.transfer ?? []).reduce((n, x) => n + (x?.byteLength ?? 0), 0);
  const counted = (channel, m, t) => {
    const kind = m?.kind ?? m?.type ?? typeof m;
    add(W.msg, `${channel} ${kind}${m?.type && m?.kind ? `:${m.type}` : ""}`, transferred(t));
    if (Array.isArray(m?.indices)) add(W.msg, `${channel} ${kind} indices`, m.indices.length);
  };
  const wrapPost = (proto, channel) => {
    const post = proto.postMessage;
    proto.postMessage = function (m, t) {
      counted(channel, m, t);
      return post.apply(this, arguments);
    };
  };
  if (globalThis.Worker) wrapPost(Worker.prototype, "to-worker");
  wrapPost(MessagePort.prototype, "port");
  if (globalThis.WorkerGlobalScope && globalThis.postMessage) {
    const post = globalThis.postMessage;
    globalThis.postMessage = function (m, t) {
      counted("to-parent", m, t);
      return post.apply(globalThis, arguments);
    };
  }
  if (globalThis.Worker && globalThis.document) {
    const Native = Worker;
    globalThis.Worker = function (...args) {
      const w = new Native(...args);
      w.addEventListener("message", ({ data }) => {
        if (data?.kind !== "event") return;
        W.events[data.type] = (W.events[data.type] ?? 0) + 1;
        if (data.type === "progress") W.progress = { have: data.have, total: data.total };
      });
      return w;
    };
    globalThis.Worker.prototype = Native.prototype;
  }
  const Typed = Object.getPrototypeOf(Uint8Array.prototype);
  for (const [proto, name, bytesOf] of [
    [Typed, "slice", function (s = 0, e = this.length) { return (Math.min(e < 0 ? this.length + e : e, this.length) - (s < 0 ? this.length + s : s)) * this.BYTES_PER_ELEMENT; }],
    [Typed, "set", function (src) { return (src?.length ?? 0) * this.BYTES_PER_ELEMENT; }],
    [ArrayBuffer.prototype, "slice", function (s = 0, e = this.byteLength) { return Math.min(e, this.byteLength) - s; }],
  ]) {
    const f = proto[name];
    proto[name] = function () {
      const bytes = bytesOf.apply(this, arguments);
      if (bytes >= 4096) add(W.copy, `${name} ${site()}`, bytes);
      return f.apply(this, arguments);
    };
  }
  for (const name of ["setTimeout", "setInterval"]) {
    const f = globalThis[name];
    globalThis[name] = function (fn, ...rest) {
      const at = site();
      add(W.timerSet, `${name} ${at}`);
      const wrapped = typeof fn === "function" ? function () { add(W.timerFired, `${name} ${at}`); return fn.apply(this, arguments); } : fn;
      return f.call(globalThis, wrapped, ...rest);
    };
  }
  const wrapAsync = (proto, name, bytesOf = () => 0) => {
    const f = proto?.[name];
    if (!f) return;
    proto[name] = function () {
      add(W.opfs, `${name} ${site()}`, bytesOf.apply(this, arguments));
      return f.apply(this, arguments);
    };
  };
  wrapAsync(globalThis.FileSystemDirectoryHandle?.prototype, "getFileHandle");
  wrapAsync(globalThis.FileSystemDirectoryHandle?.prototype, "getDirectoryHandle");
  wrapAsync(globalThis.FileSystemDirectoryHandle?.prototype, "removeEntry");
  wrapAsync(globalThis.FileSystemDirectoryHandle?.prototype, "keys");
  wrapAsync(globalThis.FileSystemFileHandle?.prototype, "createWritable");
  wrapAsync(globalThis.FileSystemFileHandle?.prototype, "getFile");
  wrapAsync(globalThis.FileSystemWritableFileStream?.prototype, "write", (d) => d?.byteLength ?? d?.length ?? 0);
  wrapAsync(Blob.prototype, "arrayBuffer", function () { return this.size; });
  const fetch = globalThis.fetch;
  globalThis.fetch = function (input) {
    add(W.fetch, `${String(input?.url ?? input).replace(/^https?:\/\/[^/]+/, "")} ${site()}`);
    return fetch.apply(globalThis, arguments);
  };
})();
