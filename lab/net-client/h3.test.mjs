// node lab/net-client/h3.test.mjs — the HTTP/3 comparison's void rules and readings (h3-cells.mjs) and its net-log reader
// (netlog.mjs): docs/transport/delivery-prior-art.md §8.1, B2, m-a, m-b, m-c; §8.2's TCP ways (T0-T2).
import http from "node:http";
import { ARMS, H_ARMS, K3_PROFILES, SHAPE, arrivals, cellRuns, coldReading, framesVoid, freshJson, hashes, mp4Parts, rangeParts, reading,
  resourcesVoid } from "./h3-cells.mjs";
import { elementVoid, fileEnd, h2Windows, requests } from "./netlog.mjs";

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};

const manifest = { frames: [{ offset: 0, length: 10, sha256: "a" }, { offset: 10, length: 5, sha256: "b" }, { offset: 15, length: 7, sha256: "c" }] };

// A range from frame 1 is a body that starts at frame 1's offset; each part is that frame's span within it.
check(JSON.stringify(rangeParts(manifest, 1, 2)) === JSON.stringify([{ i: 1, start: 0, end: 5 }, { i: 2, start: 5, end: 12 }]), "rangeParts");
check(JSON.stringify(mp4Parts({ samples: [{ end: 30, length: 4 }, { end: 50, length: 6 }] })) ===
  JSON.stringify([{ i: 0, start: 26, end: 30 }, { i: 1, start: 44, end: 50 }]), "mp4Parts: a sample ends at its mdat's end");

// Every expected frame must be in hand with the manifest's hash; a missing or wrong one voids the reading.
const good = [{ i: 0, at: 5, sha256: "a" }, { i: 1, at: 9, sha256: "b" }];
check(framesVoid(good, hashes(manifest, 0, 1)) === null, "framesVoid: all in hand and right");
check(framesVoid([good[0]], hashes(manifest, 0, 1)) === "frame 1 not in hand", "framesVoid: a missing frame");
check(framesVoid([good[0], { i: 1, at: 9, sha256: "x" }], hashes(manifest, 0, 1)) === "frame 1 off its hash", "framesVoid: a wrong hash");
check(framesVoid([good[0], { i: 1, sha256: "b" }], hashes(manifest, 0, 1)) === "frame 1 not in hand", "framesVoid: no stamp");
check(JSON.stringify(reading({ ask: 100, frames: [{ at: 130 }, { at: 120 }, { at: 160 }] })) === JSON.stringify({ ms: 60, frame0Ms: 30 }), "reading");

// B2: every expected request needs an h3 reading; an empty set never passes. m-a: after C0, a handshake between
// connectStart and connectEnd is a new connection.
const entry = (name, p, start, end) => ({ name, nextHopProtocol: p, connectStart: start, connectEnd: end });
check(resourcesVoid([entry("u", "h3", 5, 5)], ["u"], { reuse: true }) === null, "resourcesVoid: h3, reused");
check(/not h3/.test(resourcesVoid([entry("u", "h2", 5, 5)], ["u"], { reuse: true })), "resourcesVoid: h2 is void");
check(/no Resource Timing entry/.test(resourcesVoid([], ["u"], { reuse: true })), "resourcesVoid: a missing entry is void");
check(/no Resource Timing entry/.test(resourcesVoid([entry("u", "h3", 5, 5)], ["u", "v"], { reuse: true })), "resourcesVoid: each expected request");
check(/new connection/.test(resourcesVoid([entry("u", "h3", 5, 150)], ["u"], { reuse: true })), "resourcesVoid: a handshake is a new connection");
check(resourcesVoid([entry("u", "h3", 5, 150)], ["u"], { reuse: false }) === null, "resourcesVoid: C0 dials inside its clock");

// The TCP ways (§8.2): H2's requests must read h2, and an h3 one voids it, as an h2 one voids an S check.
check(resourcesVoid([entry("u", "h2", 5, 5)], ["u"], { reuse: true, protocol: "h2" }) === null, "resourcesVoid: h2 where H2 expects it");
check(/not h2/.test(resourcesVoid([entry("u", "h3", 5, 5)], ["u"], { reuse: true, protocol: "h2" })), "resourcesVoid: h3 voids an H2 check");
check(/not h2/.test(resourcesVoid([entry("u", "", 5, 5)], ["u"], { reuse: true, protocol: "h2" })), "resourcesVoid: no protocol voids an H2 check");
check(/new connection/.test(resourcesVoid([entry("u", "h2", 5, 150)], ["u"], { reuse: true, protocol: "h2" })), "resourcesVoid: an H2 GET on a new connection");
// Each TCP-ways cell repeats one of §8.1's shapes with W beside WS and H2, and W′ wherever an A/A sets a floor.
check(JSON.stringify(SHAPE) === JSON.stringify({ T0: "C0", T1: "C1", T2: "C2" }), "the TCP ways: each cell's shape");
check(JSON.stringify(ARMS.T0) === JSON.stringify(["W", "WS", "H2"]), "the TCP ways: T0's arms, cold, no A/A");
check(["T1", "T2"].every((c) => JSON.stringify(ARMS[c]) === JSON.stringify(["W", "WW", "WS", "H2"])), "the TCP ways: T1 and T2 carry W′");

// The net log: types and sources by number, times as ticks after timeTickOffset.
const T = { REQUEST_ALIVE: 1, HTTP_STREAM_REQUEST_BOUND_TO_QUIC_SESSION: 2, HTTP_STREAM_REQUEST_PROTO: 3, QUIC_SESSION: 4,
  HTTP_TRANSACTION_QUIC_SEND_REQUEST_HEADERS: 5, HTTP_TRANSACTION_READ_RESPONSE_HEADERS: 6, URL_REQUEST_JOB_FILTERED_BYTES_READ: 7 };
const SRC = { URL_REQUEST: 1, QUIC_SESSION: 13, HTTP_STREAM_JOB: 17 };
const ev = (id, src, type, time, params, phase = 0) => ({ source: { id, type: SRC[src] }, type: T[type], time: String(time), phase, params });
function log({ mediaSession = 9, mediaHost = "lab.test", protoOnly = false, partial = false } = {}) {
  return {
    constants: { logEventTypes: T, logSourceType: SRC, timeTickOffset: "1000" },
    events: [
      ev(9, "QUIC_SESSION", "QUIC_SESSION", 1, { host: "lab.test", port: 4434 }, 1),
      ev(8, "QUIC_SESSION", "QUIC_SESSION", 1, { host: mediaHost, port: 4434 }, 1),
      ev(1, "URL_REQUEST", "REQUEST_ALIVE", 2, { url: "https://lab.test:4434/h3/" }, 1),
      ev(1, "URL_REQUEST", "HTTP_STREAM_REQUEST_BOUND_TO_QUIC_SESSION", 3, { source_dependency: { id: 9, type: 13 } }),
      ev(2, "URL_REQUEST", "REQUEST_ALIVE", 10, { url: "https://lab.test:4434/h3/data/v/v.mp4?check=k" }, 1),
      protoOnly ? ev(2, "URL_REQUEST", "HTTP_STREAM_REQUEST_PROTO", 11, { proto: "h3" })
        : ev(2, "URL_REQUEST", "HTTP_STREAM_REQUEST_BOUND_TO_QUIC_SESSION", 11, { source_dependency: { id: mediaSession, type: 13 } }),
      ev(2, "URL_REQUEST", "HTTP_TRANSACTION_QUIC_SEND_REQUEST_HEADERS", 11, { headers: [":method: GET", "range: bytes=0-"] }),
      ev(2, "URL_REQUEST", "HTTP_TRANSACTION_READ_RESPONSE_HEADERS", 20, { headers: ["HTTP/1.1 206", `content-range: bytes 0-${partial ? 49 : 99}/100`] }),
      ev(2, "URL_REQUEST", "URL_REQUEST_JOB_FILTERED_BYTES_READ", 30, { byte_count: 50 }),
      ev(2, "URL_REQUEST", "URL_REQUEST_JOB_FILTERED_BYTES_READ", 45, { byte_count: 50 }),
      ev(3, "URL_REQUEST", "REQUEST_ALIVE", 12, { url: "https://lab.test:4434/h3/data/other?check=z" }, 1),
    ],
  };
}
const host = { host: "lab.test", port: 4434 };
const media = (l) => requests(l, (u) => u.includes("check=k"), host);
const page = (l) => requests(l, (u) => u === "https://lab.test:4434/h3/", host)[0];
{
  const l = log();
  const m = media(l);
  check(m.length === 1 && m[0].h3 && m[0].session === 9 && m[0].range === "bytes=0-", "netlog: the check's own request, bound to h3");
  check(fileEnd(m, 100) === 1045, "netlog: the file's last byte at the last body read, epoch ms");
  check(fileEnd(m, 101) === null, "netlog: a range that stops short of the file's end is not its last byte");
  check(elementVoid(m, page(l)) === null, "netlog: h3 on the page's own session passes");
}
check(fileEnd(media(log({ partial: true })), 100) === null, "netlog: a 206 ending mid-file is not the last byte");
check(fileEnd([{ status: "HTTP/1.1 200", contentLength: 100, contentRange: null, lastByteAt: 7 }], 100) === 7, "netlog: a whole 200 reaches the end");
check(!media(log({ protoOnly: true }))[0].h3, "netlog m-b: HTTP_STREAM_REQUEST_PROTO alone is never h3");
check(/not on h3/.test(elementVoid(media(log({ protoOnly: true })), page(log()))), "netlog m-b: void without the QUIC binding");
check(!media(log({ mediaSession: 8, mediaHost: "elsewhere.test" }))[0].h3, "netlog: a QUIC session to another host is not the arm's");
check(/new connection/.test(elementVoid(media(log({ mediaSession: 8 })), page(log()))), "netlog m-c: another QUIC session is a new connection");
check(/no media request/.test(elementVoid([], page(log()))), "netlog B2: no media request never passes");

// §8.1.1's cells: W, S and H (H′ as HH) as its table puts them; K3 only in its three profiles and never in a stock block.
check(JSON.stringify(ARMS.K1) === JSON.stringify(["W", "S", "H", "HH"]) && ARMS.K0.includes("H") && ARMS.K2.includes("H") && ARMS.K3.includes("H"),
  "K cells: arm H in each, HH in K1 alone");
check(H_ARMS.every((a) => ARMS.K1.includes(a)), "K cells: HH is an H arm");
check(cellRuns("K3", { profile: "clean-40", kind: "cubic" }) && cellRuns("K3", { profile: "none", kind: "bbr" }), "cellRuns: K3 in clean-40 and none");
check(!cellRuns("K3", { profile: "loss1-40", kind: "cubic" }) && !cellRuns("K3", { profile: "far-40", kind: "bbr" }), "cellRuns: no K3 under loss or far");
check(!cellRuns("K3", { profile: "clean-40", kind: "stock" }), "cellRuns: no K3 in a stock block");
check(cellRuns("K2", { profile: "loss3-40", kind: "stock" }) && cellRuns("K3", null), "cellRuns: other cells always; every cell with no job");
// A poll that fails under loss is not "no job": H2-ARM-EXT's C2 ran two 34 MB K3 fills in burst1-40 that way.
check(!cellRuns("K3", null, true) && cellRuns("K2", null, true), "cellRuns: no K3 once a job has announced a segment and this poll is unread");
check(K3_PROFILES.length === 3, "K3's profiles: clean-40, deep-18, none");
check(JSON.stringify(coldReading({ fetchStart: 100, responseEnd: 260, connectStart: 105, connectEnd: 215 })) === JSON.stringify({ ms: 160, connectMs: 110 }),
  "coldReading: fetchStart to responseEnd, and the connect span");
check(JSON.stringify(arrivals(1000, [{ chunks: [1030.04, 1010] }, { chunks: [1020.56] }])) === JSON.stringify([10, 20.6, 30]),
  "arrivals: every stream's chunks, after the ask, in order, to 0.1 ms");

// SC6: the HTTP/2 session's settings and largest receive window from the net log.
const h2log = {
  constants: { logEventTypes: { HTTP2_SESSION_SEND_SETTINGS: 1, HTTP2_SESSION_UPDATE_RECV_WINDOW: 2 }, logSourceType: { HTTP2_SESSION: 9 }, timeTickOffset: "0" },
  events: [
    { type: 1, time: "1", source: { type: 9, id: 1 }, params: { settings: ["[id:1 (SETTINGS_HEADER_TABLE_SIZE) value:65536]", "[id:4 (SETTINGS_INITIAL_WINDOW_SIZE) value:6291456]"] } },
    { type: 2, time: "2", source: { type: 9, id: 1 }, params: { delta: 15663105, window_size: 15728640 } },
    { type: 2, time: "3", source: { type: 9, id: 1 }, params: { delta: 10, window_size: 100 } },
  ],
};
const w2 = h2Windows(h2log);
check(w2.initialWindow === 6291456 && w2.recvWindow === 15728640 && w2.settings.length === 2, "h2Windows: SETTINGS_INITIAL_WINDOW_SIZE and the largest window");
check(h2Windows({ ...h2log, events: [] }).initialWindow === null, "h2Windows: none sent reads null, never a default");

// SC3: segment.json polled on a connection of its own each time, so no harness socket outlives a controller switch.
{
  let connections = 0;
  const server = http.createServer((req, res) => res.writeHead(req.url === "/s" ? 200 : 404).end(req.url === "/s" ? '{"kind":"bbr"}' : '{"kind":"stale"}'));
  server.on("connection", () => connections++);
  await new Promise((ok) => server.listen(0, "127.0.0.1", ok));
  const at = (p) => `http://127.0.0.1:${server.address().port}${p}`;
  const first = await freshJson(at("/s"), http.get);
  const second = await freshJson(at("/s"), http.get);
  const missing = await freshJson(at("/none"), http.get);
  server.closeAllConnections();
  server.close();
  check(first?.kind === "bbr" && second?.kind === "bbr" && missing === null, "freshJson: the body parsed, null on a 404");
  check(connections === 3, `freshJson: one connection a request, never kept alive (${connections})`);
}

console.log(failed ? `${failed} failing` : "h3 cells and net log: every claim holds");
process.exit(failed ? 1 : 0);
