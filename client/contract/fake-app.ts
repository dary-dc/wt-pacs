/**
 * The app shells' native side (lab/viewer-shell), written once more over the fake WebSocket, so each link of
 * app-session.ts is driven by every clause the WebSocket client is. docs/native/evidence/viewer-without-socket.md
 */
import type { ConnectOptions } from "./clauses.ts";

/** Where the shells' native part dials: the relay, a stand-in for an in-process QUIC client. */
const RELAY = "ws://relay.test/";
/** Small, so a fill wraps it and waits on the page's credit many times over. */
export const RING_BYTES = 64 * 1024;

type Native = { relay: (url: string) => WebSocket };
const native: Native = {
  relay: (url) => {
    const ws = new WebSocket(RELAY + (url.includes("?") ? url.slice(url.indexOf("?")) : ""));
    ws.binaryType = "arraybuffer";
    return ws;
  },
};

/** What the app gives the page: its port, each dial bringing its own channel's end (`ports[0]`), and the shared memory. */
export function appGift(shared: boolean): { port: MessagePort; ring: SharedArrayBuffer | null } {
  const { port1, port2 } = new MessageChannel();
  const ring = shared ? new SharedArrayBuffer(RING_BYTES) : null;
  port2.onmessage = ({ data, ports }) => {
    const m = JSON.parse(data as string);
    if (m.link === "dial") bridge(ports[0], m.url, ring && new Uint8Array(ring));
  };
  return { port: port1, ring };
}

function bridge(port: MessagePort, url: string, ring: Uint8Array | null) {
  const ws = native.relay(url);
  let written = 0, read = 0;
  const waiting: Uint8Array[] = [];
  const post = (o: object) => port.postMessage(JSON.stringify(o));
  // A write is whole and contiguous: a part that does not fit before the ring's end starts the next lap.
  const flush = () => {
    while (ring && waiting.length) {
      const part = waiting[0];
      let at = written % RING_BYTES;
      const skip = at + part.length > RING_BYTES ? RING_BYTES - at : 0;
      if (written + skip + part.length - read > RING_BYTES) return;
      written += skip;
      at = written % RING_BYTES;
      ring.set(part, at);
      written += part.length;
      read += skip;
      waiting.shift();
      post({ link: "at", at, n: part.length });
    }
  };
  ws.onopen = () => post({ link: "open" });
  ws.onmessage = ({ data }) => {
    if (typeof data === "string") return void port.postMessage(data);
    if (!ring) return void port.postMessage(data, [data as ArrayBuffer]);
    const bytes = new Uint8Array(data as ArrayBuffer);
    for (let i = 0; i < bytes.length; i += RING_BYTES / 4) waiting.push(bytes.subarray(i, i + RING_BYTES / 4));
    flush();
  };
  ws.onclose = ({ code, reason }) => {
    post({ link: "close", code, reason });
    port.close();
  };
  port.onmessage = ({ data }) => {
    if (!(data as string).startsWith('{"link"')) return void ws.send(data as string);
    const m = JSON.parse(data as string);
    if (m.link === "read") (read += m.n), flush();
    if (m.link === "close") ws.close(1000);
  };
}

/** The scheme `viewer:` answered as ios/Shell.swift answers it, by a `fetch` stand-in on the global scope. */
export function installAppScheme() {
  const real = globalThis.fetch;
  const cut = seeded(0x5eed);
  const sessions = new Map<string, WebSocket>();
  let next = 0;
  globalThis.fetch = (async (input: string | URL | Request, init?: RequestInit) => {
    const url = new URL(String(input));
    if (url.protocol !== "viewer:") return real(input, init);
    const ws = sessions.get(url.searchParams.get("session") ?? "");
    if (url.pathname.endsWith("/up")) return ws?.send(url.searchParams.get("m")!), new Response(null, { status: 204 });
    const id = String(++next);
    const relay = native.relay(String(input));
    sessions.set(id, relay);
    return new Promise<Response>((resolve) => {
      let body!: ReadableStreamDefaultController<Uint8Array>;
      const record = (kind: number, payload: Uint8Array) => {
        const all = new Uint8Array(5 + payload.length);
        all[0] = kind;
        new DataView(all.buffer).setUint32(1, payload.length, true);
        all.set(payload, 5);
        // A media payload stays one piece after its header's cut: the clauses count a read per media chunk.
        for (let i = 0; i < all.length; ) {
          const n = kind !== 0 ? 1 + Math.floor(cut() * 8) : i === 0 ? 1 + Math.floor(cut() * 5) : all.length;
          body.enqueue(all.subarray(i, i + n));
          i += n;
        }
      };
      const stream = new ReadableStream<Uint8Array>({ start: (c) => void (body = c) });
      relay.onopen = () => resolve(new Response(stream, { headers: { "Carrier-Session": id } }));
      relay.onmessage = ({ data }) =>
        typeof data === "string" ? record(1, new TextEncoder().encode(data)) : record(0, new Uint8Array(data as ArrayBuffer));
      relay.onclose = ({ code, reason }) => {
        sessions.delete(id);
        resolve(new Response(null, { status: 502 }));
        record(2, new TextEncoder().encode(JSON.stringify({ code, reason })));
        body.close();
      };
      init?.signal?.addEventListener("abort", () => relay.close(1000));
    });
  }) as typeof fetch;
}

/** WebKit may hand the body on in pieces of any size: a record is cut at seeded boundaries, its header included. */
function seeded(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32;
  };
}

export type AppLinkKind = "port" | "shared" | "scheme";

/** The options a shell's page gives the `app` client for each link. */
export function appOptions(kind: AppLinkKind, options: ConnectOptions = {}): ConnectOptions & { wsUrl: string; app?: ReturnType<typeof appGift> } {
  if (kind === "scheme") return { ...options, wsUrl: "viewer://app/carrier" };
  return { ...options, wsUrl: "port:", app: appGift(kind === "shared") };
}

/** The links' own claims, beyond the clauses every client meets. */
export async function runAppLinkClauses(
  name: string,
  open: () => Promise<{ requestFrame(i: number): Promise<{ bytes: Uint8Array }>; close(): void }>,
  last: () => { pushFrame(i: number, c: Uint8Array): void; pushRefusal(i: number, reason: string): void },
  check: (cond: boolean, what: string) => void,
) {
  /** A FoD message the server sends reaches the session: a refused ask is rejected with the server's reason. */
  const s = await open();
  const refused = s.requestFrame(4).then(() => "delivered", (e) => String(e?.message ?? e));
  await new Promise((r) => setTimeout(r, 30));
  last().pushRefusal(4, "no such frame");
  const reason = await Promise.race([refused, new Promise((r) => setTimeout(() => r("still pending"), 2000))]);
  check(String(reason).includes("no such frame"), `${name}: a server's refusal reaches the ask (${reason})`);

  /** Frames three times the ring, back to back, arrive byte for byte: no write lands on bytes the page has not read. */
  const big = (i: number) => Uint8Array.from({ length: 3 * RING_BYTES + 17 * i }, (_, k) => (k * 31 + i) & 255);
  const asked = [5, 6, 7].map((i) => s.requestFrame(i));
  await new Promise((r) => setTimeout(r, 30));
  for (const i of [5, 6, 7]) last().pushFrame(i, big(i));
  const got = await Promise.race([Promise.all(asked), new Promise<null>((r) => setTimeout(() => r(null), 5000))]);
  const exact = got?.every((f, k) => {
    const want = big(5 + k);
    return f.bytes.length === want.length && f.bytes.every((b, j) => b === want[j]);
  });
  check(exact === true, `${name}: frames larger than the ring arrive exact (${got ? "compared" : "not all arrived"})`);

  /** The downloader's telemetry calls `session.link?.()`: a carrier's own field of that name would throw there. */
  const link = (s as { link?: unknown }).link;
  check(link === undefined || typeof link === "function", `${name}: \`link\` is the telemetry's method or absent (${typeof link})`);
  s.close();
}
