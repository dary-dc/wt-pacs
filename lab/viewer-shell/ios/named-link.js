// The page's side of the named buffer link, injected by the shell before the page's scripts: our worker sees the port
// link of client/transport/ts/app-session.ts with no shared memory. docs/app/evidence/iphone-named-buffer-link.md §The link
// The shell's prefix: SLOW_MS, each notice handled that long late, in order (the slow page); PER_SLOT, each slot's own buffer.
{
  const SLOT_UNITS = (1 << 20) / 2;
  const send = (m) => webkit.messageHandlers.link.postMessage(m);
  const dials = new Map();
  let last = 0;
  const stats = { frames: 0, bytes: 0, stringMs: 0, passMs: 0, texts: 0, dropped: 0 };
  globalThis.__namedLinkStats = stats;
  const { port1: app, port2 } = new MessageChannel();
  app.onmessage = ({ data, ports }) => {
    const m = typeof data === "string" && data.startsWith('{"link":"dial"') ? JSON.parse(data) : null;
    if (!m) return;
    const d = ++last;
    dials.set(d, ports[0]);
    ports[0].onmessage = ({ data }) => send({ op: "up", d, text: data });
    send({ op: "dial", d, url: m.url });
  };

  /** The slot's units into a new buffer, its only copy, handed to our worker; the string is not kept past the pass. */
  function slotToWorker(port, slot, n) {
    const t0 = performance.now();
    const s = PER_SLOT ? webkit.buffers[`ring${slot}`].asUTF16String() : webkit.buffers.ring.asUTF16String();
    const t1 = performance.now();
    const out = new ArrayBuffer(n);
    const units = new Uint16Array(out, 0, n >> 1);
    const base = PER_SLOT ? 0 : slot * SLOT_UNITS;
    for (let i = 0; i < units.length; i++) units[i] = s.charCodeAt(base + i);
    if (n & 1) new Uint8Array(out)[n - 1] = s.charCodeAt(base + (n >> 1)) & 255;
    port.postMessage(out, [out]);
    stats.stringMs += t1 - t0;
    stats.passMs += performance.now() - t1;
    stats.frames += 1;
    stats.bytes += n;
  }

  function handle(m) {
    const port = dials.get(m.d);
    if (m.text !== undefined) {
      stats.texts += 1;
      port?.postMessage(m.text);
      if (m.text.startsWith('{"link":"close"')) dials.delete(m.d);
      return;
    }
    if (port) slotToWorker(port, m.slot, m.n);
    else stats.dropped += 1;
    send({ op: "free", slot: m.slot });
  }

  let chain = Promise.resolve();
  const late = () => new Promise((r) => setTimeout(r, SLOW_MS));
  globalThis.__namedLink = SLOW_MS > 0 ? (m) => void (chain = chain.then(late).then(() => handle(m))) : handle;
  globalThis.viewerApp = Promise.resolve({ port: port2, ring: null });
}
