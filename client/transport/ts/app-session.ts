/**
 * The WebSocket mapping's bytes carried to the app with no socket: on the app's own scheme (`viewer:`), or on a
 * `MessagePort` the app handed the page (`port:`). docs/native/evidence/viewer-without-socket.md §The links
 */

import type { FodMsg } from "./wire.ts";
import { closedReasonOf, FrameSession, openingAskUrl, settleWithin, type ConnectOptions } from "./frame-session.ts";

export type { ConnectOptions, FrameResult, OpeningFill } from "./frame-session.ts";

type Link = {
  opened: Promise<void>;
  send(text: string): void;
  close(): void;
};

/** Android's shared memory reaches only the page's window (androidx.webkit's postWebMessage), so it comes beside the port. */
export type AppGift = { port: MessagePort; ring: SharedArrayBuffer | null };

type Sink = {
  text(message: string): void;
  bytes(chunk: Uint8Array): void;
  closed(code: number, reason: string): void;
};

export class TransportSession extends FrameSession {
  private carrier!: Link;

  private constructor(options: ConnectOptions) {
    super({ ...options, readMin: undefined });
  }

  /** `options.wsUrl` names the link; `options.app` is what the app gave the page for `port:`. */
  static async connect(
    _url: string,
    _certSha256: string,
    options: ConnectOptions & { app?: AppGift } = {},
  ): Promise<TransportSession> {
    const at = options.wsUrl ?? "";
    const target = options.fill ? openingAskUrl(at, options.fill) : at;
    const session = new TransportSession(options);
    let media!: ReadableStreamDefaultController<Uint8Array>;
    let closed = "session closed: the media stream broke";
    const sink: Sink = {
      text: (m) => session.onControl(JSON.parse(m) as FodMsg),
      bytes: (b) => media.enqueue(b),
      closed: (code, reason) => {
        closed = closedReasonOf({ closeCode: code > 4000 && code < 5000 ? code - 4000 : code, reason });
        // Before the bytes already here are read, as ws-session.ts: a frame the close cut short is the session's loss.
        session.markClosed(closed);
        media.close();
      },
    };
    const stream = new ReadableStream<Uint8Array>({ start: (c) => void (media = c) });
    if (at.startsWith("port:")) {
      if (!options.app) throw new Error("the app gave the page no port");
      session.carrier = portLink(options.app, target, sink);
    } else session.carrier = schemeLink(target, sink);
    await settleWithin(session.carrier.opened, () => session.carrier.close(), options.dialMs);
    void session.pumpFramedStream(stream).then(() => {
      session.failAll(closed);
      session.close();
    });
    // The app's native part sends the opening fill behind its open, as the server does behind the 101.
    if (options.fill) session.armFill(options.fill.from, options.fill.to, options.fill.onFrame, options.fill.onError);
    return session;
  }

  protected async sendFod(msg: FodMsg) {
    this.carrier.send(JSON.stringify(msg));
  }

  close() {
    this.carrier.close();
  }
}

/** Kinds of a record on the scheme's body, each `[kind u8][len u32 LE][payload]`; the app writes them (ios/Shell.swift). */
const BYTES = 0, TEXT = 1, CLOSE = 2;

function schemeLink(target: string, sink: Sink): Link {
  const abort = new AbortController();
  let session = "";
  let ended = false;
  const end = (code: number, reason: string) => {
    if (!ended) (ended = true), sink.closed(code, reason);
  };
  const response = fetch(target, { signal: abort.signal, cache: "no-store" }).then((r) => {
    if (!r.ok || !r.body) throw new Error(`the app's scheme answered ${r.status}`);
    session = r.headers.get("Carrier-Session") ?? "";
    return r.body;
  });
  void response.then(
    (body) => readRecords(body, sink).then(
      (close) => end(close?.code ?? 1006, close?.reason ?? "the app's stream ended"),
      (e) => end(1006, String(e)),
    ),
    (e) => end(1006, String(e)),
  );
  const up = (m: string) =>
    void fetch(`${target.split("?")[0]}/up?session=${session}&m=${encodeURIComponent(m)}`, { cache: "no-store" }).catch(() => {});
  return {
    opened: response.then(() => {}),
    send: up,
    close: () => {
      // The abort is the close: the app's handler is stopped and closes the relay (ios/Shell.swift, `stop`).
      abort.abort();
      end(1000, "closed by the page");
    },
  };
}

/** A BYTES payload is handed on as it lands, a view of the chunk with no copy; a TEXT or CLOSE payload is gathered. */
async function readRecords(body: ReadableStream<Uint8Array>, sink: Sink): Promise<{ code: number; reason: string } | null> {
  const head = new Uint8Array(5);
  let have = 0, kind = -1, left = 0;
  let gathered: Uint8Array[] = [];
  const reader = body.getReader();
  for (;;) {
    const { value, done } = await reader.read();
    if (done) return null;
    let i = 0;
    while (i < value.length) {
      if (kind < 0) {
        const n = Math.min(5 - have, value.length - i);
        head.set(value.subarray(i, i + n), have);
        (have += n), (i += n);
        if (have < 5) break;
        kind = head[0];
        left = new DataView(head.buffer).getUint32(1, true);
        (have = 0), (gathered = []);
      }
      const n = Math.min(left, value.length - i);
      const part = value.subarray(i, i + n);
      (left -= n), (i += n);
      if (kind === BYTES) {
        if (n) sink.bytes(part);
      } else gathered.push(part);
      if (left > 0) continue;
      if (kind !== BYTES) {
        const text = new TextDecoder().decode(join(gathered));
        if (kind === TEXT) sink.text(text);
        if (kind === CLOSE) return JSON.parse(text);
      }
      kind = -1;
    }
  }
}

function join(parts: Uint8Array[]): Uint8Array {
  const out = new Uint8Array(parts.reduce((s, p) => s + p.length, 0));
  let at = 0;
  for (const p of parts) out.set(p, at), (at += p.length);
  return out;
}

/**
 * Text on a dial's port is a FoD message, or the link's own when it carries `link`: `open`, `close` and `at` (a write of
 * `n` bytes at `at` in the shared memory). docs/native/evidence/viewer-without-socket.md
 */
function portLink(app: AppGift, target: string, sink: Sink): Link {
  // Each dial gets its own channel, so a re-dial's session never reads the last one's messages.
  const { port1: port, port2 } = new MessageChannel();
  let resolve!: () => void, reject!: (e: Error) => void;
  const opened = { promise: new Promise<void>((y, n) => ((resolve = y), (reject = n))), resolve: () => resolve(), reject: (e: Error) => reject(e) };
  const ring = app.ring && new Uint8Array(app.ring);
  let ended = false;
  const end = (code: number, reason: string) => {
    if (ended) return;
    ended = true;
    port.onmessage = null;
    opened.reject(new Error(`the app's link closed (${code} ${reason})`));
    sink.closed(code, reason);
  };
  port.onmessage = ({ data }) => {
    if (typeof data !== "string") return void sink.bytes(new Uint8Array(data as ArrayBuffer));
    if (!data.startsWith('{"link"')) return void sink.text(data);
    const m = JSON.parse(data) as { link: string; at?: number; n?: number; skip?: number; code?: number; reason?: string };
    if (m.link === "open") opened.resolve();
    else if (m.link === "at" && ring) {
      // Copied out before the credit goes back, after which the app may write over it.
      sink.bytes(ring.slice(m.at!, m.at! + m.n!));
      // The ring's tail the app skipped before this write is free only now that what lay before it is read.
      port.postMessage(JSON.stringify({ link: "read", n: m.n! + (m.skip ?? 0) }));
    } else if (m.link === "close") end(m.code ?? 1006, m.reason ?? "");
  };
  port.onmessageerror = () => end(1011, "the app's message could not be read here");
  app.port.postMessage(JSON.stringify({ link: "dial", url: target }), [port2]);
  opened.promise.catch(() => {});
  return {
    opened: opened.promise,
    send: (text) => port.postMessage(text),
    close: () => {
      if (!ended) port.postMessage(JSON.stringify({ link: "close" }));
      end(1000, "closed by the page");
    },
  };
}
