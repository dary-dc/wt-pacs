// wire.ts
var utf8Encoder = new TextEncoder();
var utf8Decoder = new TextDecoder();
function encodeFodMsg(msg) {
  const body = utf8Encoder.encode(JSON.stringify(msg));
  const out = new Uint8Array(4 + body.length);
  new DataView(out.buffer).setUint32(0, body.length, true);
  out.set(body, 4);
  return out;
}
function decodeFodBody(body) {
  return JSON.parse(utf8Decoder.decode(body));
}
function openingAskUrl(url, list) {
  return `${url}${url.includes("?") ? "&" : "?"}ask=list:${list.from}-${list.to}`;
}
var MAX_FRAME_LEN = 64 * 1024 * 1024;
function hexToBytes(hex) {
  if (hex.length % 2 !== 0) throw new Error("hex length must be even");
  const out = new Uint8Array(hex.length / 2);
  for (let i = 0; i < out.length; i++) {
    out[i] = parseInt(hex.slice(i * 2, i * 2 + 2), 16);
  }
  return out;
}

// frame-session.ts
function settleWithin(ready, close, ms) {
  if (!ms) return ready.then(() => {
  });
  let timer;
  const late = new Promise((_, reject) => {
    timer = setTimeout(() => {
      reject(Object.assign(new Error(`the dial did not settle in ${ms} ms`), { name: "DialTimeoutError" }));
      close();
    }, ms);
  });
  return Promise.race([ready, late]).then(() => {
  }).finally(() => clearTimeout(timer));
}
function closedReasonOf(info) {
  const code = info?.closeCode ?? 0;
  const why = info?.reason ? `: ${info.reason}` : "";
  return `session closed (code ${code})${why}`;
}
var WireBuffers = class {
  constructor(cap) {
    this.cap = cap;
  }
  free = [];
  take(len) {
    const buf = this.free.pop();
    return new Uint8Array(buf && buf.byteLength >= len ? buf : new ArrayBuffer(len), 0, len);
  }
  release(buffer) {
    if (this.free.length < this.cap) this.free.push(buffer);
  }
};
var FrameSession = class {
  list = null;
  /** `performance.now()` of the last byte any stream delivered: what a dead path stops moving. */
  lastByteAt = 0;
  reads = 0;
  /** Set once the session is gone. */
  closedReason = null;
  wire;
  constructor(options) {
    this.wire = new WireBuffers(options.wireBuffers ?? 0);
  }
  /** First reason wins: the stream ending and `closed` settling are the same event twice. */
  failAll(reason) {
    this.closedReason ??= reason;
    const list = this.list;
    this.list = null;
    if (list) for (const index of list.pending) list.onError(index, this.closedReason);
  }
  /** Gone, though the bytes already here are still read: a frame they cut short is then a loss of the session's, not a refusal. */
  markClosed(reason) {
    this.closedReason ??= reason;
  }
  deliver(frameIndex, bytes, receivedMs) {
    const list = this.list;
    list?.pending.delete(frameIndex);
    list?.onFrame(toResult(frameIndex, list.askMs, bytes, receivedMs));
  }
  /** Named to the newest list whatever list the frame was written under, as every frame that arrives is. */
  failFrame(frameIndex, reason) {
    const list = this.list;
    list?.pending.delete(frameIndex);
    list?.onError(frameIndex, reason);
  }
  onControl(msg) {
    if (msg.op === "frame_error") this.failFrame(msg.frame_index, msg.reason ?? "frame error");
  }
  newAccumulator() {
    return new ByteAccumulator(() => this.lastByteAt = performance.now());
  }
  /** Read envelopes until the stream ends. docs/CLIENTS.md#a-truncated-frame-is-a-failure */
  async pumpFramedStream(stream) {
    const onRead = () => {
      this.lastByteAt = performance.now();
      this.reads += 1;
    };
    const reader = stream.getReader();
    const buf = new ByteAccumulator(onRead);
    try {
      for (; ; ) {
        const env = await readEnvelope(reader, buf, this.wire);
        if (!env) break;
        if (env.ok) {
          this.deliver(env.index, env.codestream, performance.now());
          continue;
        }
        if (env.index >= 0) this.failFrame(env.index, env.lost);
        break;
      }
    } catch {
    }
    await reader.cancel().catch(() => {
    });
  }
  /** On the wire as `want`, replacing the last list; `forget` names frames had here, to be written again. */
  want(order, forget, onFrame, onError = () => {
  }) {
    if (this.closedReason) throw new Error(`session unavailable: ${this.closedReason}`);
    this.arm(order, onFrame, onError);
    this.sendFod(forget.length ? { op: "want", order, forget } : { op: "want", order }).catch(() => {
    });
  }
  arm(order, onFrame, onError) {
    const pending = /* @__PURE__ */ new Set();
    for (const [a, b] of order) for (let i = a; a <= b ? i <= b : i >= b; i += a <= b ? 1 : -1) pending.add(i);
    this.list = { pending, askMs: performance.now(), onFrame, onError };
  }
  stats() {
    return {
      closed: this.closedReason,
      lastByteAt: this.lastByteAt,
      mediaReads: this.reads
    };
  }
  /** A wire buffer the consumer has finished with, back into the ring. */
  releaseWireBuffer(buffer) {
    this.wire.release(buffer);
  }
};
function toResult(frameIndex, askMs, bytes, receivedMs) {
  return { frameIndex, bytes, timing: { askMs, lastChunkMs: receivedMs } };
}
var be32 = (b) => new DataView(b.buffer, b.byteOffset, 4).getUint32(0, false);
var le32 = (b) => new DataView(b.buffer, b.byteOffset, 4).getUint32(0, true);
async function fillTo(reader, buf, n) {
  while (buf.length < n) {
    const { value, done } = await reader.read();
    if (done) return false;
    if (value) buf.push(value);
  }
  return true;
}
async function readEnvelope(reader, buf, wire) {
  if (!await fillTo(reader, buf, 4)) return null;
  const len = be32(buf.take(4));
  if (!await fillTo(reader, buf, 4)) return { ok: false, index: -1, lost: "truncated before its index" };
  const index = be32(buf.take(4));
  if (len < 4 || len > MAX_FRAME_LEN) return { ok: false, index, lost: `invalid frame length ${len}` };
  if (!await fillTo(reader, buf, len - 4)) return { ok: false, index, lost: `truncated: ${buf.length} of ${len - 4} bytes` };
  return { ok: true, index, codestream: buf.take(len - 4, wire.take(len - 4)) };
}
var ByteAccumulator = class {
  constructor(onBytes) {
    this.onBytes = onBytes;
  }
  parts = [];
  len = 0;
  push(chunk) {
    this.onBytes();
    this.parts.push(chunk);
    this.len += chunk.length;
  }
  get length() {
    return this.len;
  }
  /** Consume `n` bytes from the front, into `out` when the caller owns a buffer for them. */
  take(n, out = new Uint8Array(n)) {
    if (n > this.len) throw new Error("take past length");
    let filled = 0;
    while (filled < n) {
      const head = this.parts[0];
      const need = n - filled;
      if (head.length <= need) {
        out.set(head, filled);
        filled += head.length;
        this.parts.shift();
      } else {
        out.set(head.subarray(0, need), filled);
        this.parts[0] = head.subarray(need);
        filled += need;
      }
    }
    this.len -= n;
    return out;
  }
};

// session.ts
var TransportSession = class _TransportSession extends FrameSession {
  constructor(transport, controlWriter, options) {
    super(options);
    this.transport = transport;
    this.controlWriter = controlWriter;
  }
  static async connect(wtUrl, certSha256, options = {}) {
    const list = options.list;
    const pinned = certSha256 ? { serverCertificateHashes: [{ algorithm: "sha-256", value: hexToBytes(certSha256) }] } : {};
    let transport;
    try {
      transport = new WebTransport(list ? openingAskUrl(wtUrl, list) : wtUrl, pinned);
      await settleWithin(transport.ready, () => transport.close(), options.dialMs);
    } catch (e) {
      throw Object.assign(e, { unreached: true });
    }
    const bi = await transport.createBidirectionalStream().catch(async (err) => {
      throw new Error(await transport.closed.then(closedReasonOf, () => `session closed: ${err?.message ?? String(err)}`));
    });
    const controlWriter = bi.writable.getWriter();
    const session = new _TransportSession(transport, controlWriter, options);
    if (list) session.arm([[list.from, list.to]], list.onFrame, list.onError);
    session.watchClosed();
    session.pumpUni(transport.incomingUnidirectionalStreams);
    session.pumpControl(bi.readable);
    return session;
  }
  /** docs/CLIENTS.md#a-closed-session-is-noticed-at-once. */
  watchClosed() {
    this.transport.closed.then(
      (info) => this.failAll(closedReasonOf(info)),
      (err) => this.failAll(`session closed: ${err?.message ?? String(err)}`)
    );
  }
  async pumpUni(incoming) {
    const reader = incoming.getReader();
    try {
      for (; ; ) {
        const { value: stream, done } = await reader.read();
        if (done || !stream) break;
        void this.pumpFramedStream(stream);
      }
    } catch {
    } finally {
      this.failAll("session closed: the media stream ended");
    }
  }
  async pumpControl(readable) {
    const reader = readable.getReader();
    const buf = this.newAccumulator();
    try {
      for (; ; ) this.onControl(await readFodFrom(reader, buf));
    } catch {
    }
  }
  /** The connection's own counters where the browser keeps them (WebTransport `getStats`: Firefox, not Chromium 158); ms. */
  async link() {
    const s = await this.transport.getStats?.().catch(() => null);
    return s ? { rttMs: s.smoothedRtt, packetsSent: s.packetsSent, packetsLost: s.packetsLost } : null;
  }
  async sendFod(msg) {
    await this.controlWriter.write(encodeFodMsg(msg));
  }
  close() {
    try {
      this.transport.close();
    } catch {
    }
  }
};
async function readFodFrom(reader, buf) {
  if (!await fillTo(reader, buf, 4)) throw new Error("control stream ended");
  const bodyLen = le32(buf.take(4));
  if (!await fillTo(reader, buf, bodyLen)) throw new Error("control stream ended mid-message");
  return decodeFodBody(buf.take(bodyLen));
}
export {
  TransportSession
};
