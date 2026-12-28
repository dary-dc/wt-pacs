// The page's lab parameters load from lab/, which only the dev host serves: client/README.md §The viewer.
// The metadata names the codec: only that codec's modules and WASM are fetched ahead (lab/page-open/codec.html).
{
  // Relative to this script, so a page naming its code under the build key loads all of it there: deploy/README.md.
  const at = ((src) => (p) => new URL(p, src).pathname)(document.currentScript.src);
  const q = new URLSearchParams(location.search);
  const asked = ["opts", "wt", "hash", "metadata", "post", "origin", "busy", "cine", "check", "deadline", "mutate", "trace", "settle", "after", "held"].filter((k) => q.has(k));
  // `?series=<id>`, one of several series on this host, else the one it serves: client/README.md §The viewer, *Several series*.
  const id = q.get("series");
  const named = id === null || /^[\w-]+$/.test(id);
  globalThis.viewerSeries = id === null ? { metadata: "/series/metadata", transport: "/wt/dev-transport.json" }
    : { metadata: `/series/${id}/metadata`, transport: `/wt/${id}/dev-transport.json` };
  globalThis.viewerLab = !named ? Promise.reject(new Error(`refused: series ${JSON.stringify(id)} — one name of letters, digits, _ and -`))
    : !asked.length ? Promise.resolve({ opts: {} }) : import("/lab/viewer/levers.js").then((m) => m.levers(q), () => {
      throw new Error(`refused: ?${asked.join(", ?")} — lab parameters, which this host does not honour`);
    });
  globalThis.viewerMetadata = globalThis.viewerLab.then((lab) => fetch(lab.metadata ?? viewerSeries.metadata)).then((r) => {
    if (!r.ok) throw new Error(`refused: ${r.url} answered ${r.status}`);
    return r.json();
  });
  const link = (rel, href, as) => {
    const l = Object.assign(document.createElement("link"), { rel, href, crossOrigin: "anonymous" });
    if (as) l.as = as;
    document.head.append(l);
  };
  // `?client=`, else the transport file, names the client; its module is the first file, TS's preloaded by the HTML. docs/CLIENTS.md §Choosing the client
  const CLIENTS = {
    ts: [at("../transport/ts/dist/session.js")],
    ws: [at("../transport/ts/dist/ws-session.js")],
    wasm: [at("../transport/wasm/session-adapter.js"), at("../transport/wasm/pkg/transport_wasm.js"), at("../transport/wasm/pkg/transport_wasm_bg.wasm")],
  };
  globalThis.viewerTransportFile = globalThis.viewerLab.then((lab) => lab.transport ?? fetch(viewerSeries.transport).then((r) => {
    if (!r.ok) throw new Error(`refused: ${r.url} answered ${r.status}`);
    return r.json();
  }));
  // Without WebTransport (Safari before 26.4) the WebSocket is the client a link does not name: docs/CLIENTS.md §Choosing the client.
  const webTransport = typeof WebTransport !== "undefined";
  // A dialling link dials before the transport file lands, which then checks the link's port: viewer/dial-link.js.
  const dialling = webTransport && q.has("port") && (q.get("delivery") ?? "view") === "view";
  globalThis.viewerTransport = (dialling ? globalThis.viewerLab.then((lab) => lab.transport ?? {}) : globalThis.viewerTransportFile).then((t) => {
    const client = q.get("client") ?? (webTransport ? t.client ?? "ts" : "ws");
    if (!Object.hasOwn(CLIENTS, client)) throw new Error(`refused: client ${JSON.stringify(client)} — ts, wasm or ws`);
    if (client === "wasm") for (const f of CLIENTS.wasm) link("preload", f, f.endsWith(".wasm") ? "fetch" : "script");
    return { ...t, client, module: CLIENTS[client][0], fallback: client === "ts" ? CLIENTS.ws[0] : undefined };
  });
  const preloadCodec = (m) => {
    const dec = at("../decode");
    const av1 = m.codec === "av1";
    const modules = av1 ? ["av1.js", "av1-payload.js", "av1-frame.js", "av1-webcodecs.js", "av1-probe.js"] : ["htj2k.js"];
    for (const f of [...modules, "wasm-glue.js", ...(m.digests ? ["xxh3.js"] : [])]) link("preload", `${dec}/${f}`, "script");
    // dav1d is the decoder workers' to fetch, on a refusal alone: docs/client/evidence/dav1d-fetched-on-need.md
    if (!av1) for (const f of ["openjph.js", "openjph.wasm"]) link("preload", `${dec}/wasm/built/openjph/${f}`, "fetch");
    if (m.digests) link("preload", `${dec}/wasm/built/xxh3/xxh3.wasm`, "fetch");
  };
  // Each is read by the page, which loads later: a refusal that lands first is not left unhandled.
  for (const p of [globalThis.viewerMetadata, globalThis.viewerTransportFile, globalThis.viewerTransport]) p.catch(() => {});
  // A dialling link is an AV1 view's, which carries no digests.
  if (dialling) preloadCodec({ codec: "av1" });
  else globalThis.viewerMetadata.then(preloadCodec, () => {});
}
