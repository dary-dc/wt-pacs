// What the downloader's worker sees of the network and of its sessions, each row at the shared clock in unix ms.
// Imported before the downloader, so its sessions are dialled through the wrapped constructor. claude/network-change-theory:docs/transport/evidence/network-change.md §6
const channel = new BroadcastChannel("wtpacs-events");
const at = () => performance.timeOrigin + performance.now();
const note = (kind, fields = {}) => channel.postMessage({ kind, at: at(), ...fields });
const said = (e) => String(e?.message ?? e);

const link = () => {
  const c = navigator.connection;
  return c ? { type: c.type, effectiveType: c.effectiveType, rttMs: c.rtt, downlinkMbps: c.downlink } : null;
};
for (const kind of ["online", "offline"]) addEventListener(kind, () => note(kind, { link: link() }));
navigator.connection?.addEventListener?.("change", () => note("change", { link: link() }));
new BroadcastChannel("wtpacs-emulate").onmessage = (e) => {
  note("emulated", { event: e.data });
  navigator.connection?.dispatchEvent(new Event(e.data));
};

const NativeTransport = globalThis.WebTransport;
let dials = 0;
if (NativeTransport) {
  globalThis.WebTransport = class extends NativeTransport {
    #dial;
    constructor(url, options) {
      const dial = ++dials;
      note("dial", { dial, ask: new URL(url).searchParams.get("ask") });
      super(url, options);
      this.#dial = dial;
      this.ready.then(() => note("dial-ready", { dial }), (e) => note("dial-failed", { dial, reason: said(e) }));
      this.closed.then(
        (info) => note("closed", { dial, code: info?.closeCode ?? null, reason: info?.reason ?? "" }),
        (e) => note("closed", { dial, error: e?.name ?? "Error", reason: said(e) }),
      );
    }

    close(info) {
      note("close", { dial: this.#dial });
      return super.close(info);
    }
  };
}

const nativeFetch = globalThis.fetch;
globalThis.fetch = async (input, init) => {
  const url = new URL(String(input?.url ?? input), location.href).pathname;
  note("fetch", { url });
  try {
    const r = await nativeFetch(input, init);
    note("fetch-done", { url, status: r.status });
    return r;
  } catch (e) {
    note("fetch-failed", { url, reason: said(e) });
    throw e;
  }
};
