// A pretend link and a server loop written from the rules, under the page's real want code (`client/view/controller.js`
// and `store.js`), the downloader's want path written from `client/transport/downloader.js`. A stand-in: it gives the
// order frames land in, not a reader's time. docs/design/evidence/list-losses-traced.md §2
const clock = { t: 0 };
Object.defineProperty(globalThis, "performance", { value: { timeOrigin: 0, now: () => clock.t }, configurable: true });
const { Controller } = await import("../../../client/view/controller.js");

export const PACKET = 1452;
/** quinn-proto 0.11.19's default `send_window`: 8 × 1.25 MB written and not yet acknowledged. */
export const SEND_WINDOW = 10_000_000;
const ASK_DEPTH = 4;
const CHANNEL = 8;

/** The three links of the rows: rate in bytes a ms, one-way delay in ms, and the congestion window and smoothed round trip
 * (ms) the server read at a gesture's visit's end (the rows' medians), which a gesture starts from; `window`, the bytes
 * written and not yet acknowledged past which a write waits, fitted to the rows' landing orders (quinn's own is 10 MB; the
 * page's flow-control credit is not read): list-losses-traced.md §2. */
export const LINKS = {
  r40: { rate: 2500, oneWay: 20, cwnd: 290_000, srtt: 110, window: 6_000_000 },
  r150: { rate: 2500, oneWay: 75, cwnd: 530_000, srtt: 210, window: 6_000_000 },
  c725: { rate: 12_875, oneWay: 13, cwnd: 11_000_000, srtt: 555, window: 8_000_000 },
  /** c725 with the network queue held at `bbr-bound`'s measured 51 ms: docs/design/evidence/list-two-gains.md §1. */
  c725q: { rate: 12_875, oneWay: 13, cwnd: 990_000, srtt: 77, window: 8_000_000 },
};

/**
 * The server's rules, each as the build had it or as §4 of the spec has it:
 * `rank` "bands" (each list above every earlier one) or "fifo" (each stream one below the last);
 * `onMessage` "begins" (a message ends the bound's wait and a frame is begun) or "waits" (the bound is read again);
 * `limit` "cwnd" (unsent under the congestion window), a number of bytes, or an object whose every part must hold: `unsent`
 * bytes, `frames` written and not acknowledged whole, `bytes` the sizes of those frames, or `rate`, bytes written and not
 * acknowledged under `rate` × in flight / srtt × min_rtt (docs/design/evidence/list-under-way-limit.md §1); any limit but
 * "cwnd" holds today's asks and fill too;
 * `twice` "timer" (a delivery is forgotten one round trip after the next list), "again" (a bit per frame, cleared by `again`)
 * or "acked" (skipped while in quinn, forgotten once acknowledged whole);
 * `stale`, a frame written and not all sent when a list arrives that does not open with it: "finish" (the spec), "pause"
 * (ranked under every write until the walk reaches it again, its unsent bytes outside the limit) or "cancel" (reset, its bit
 * cleared), or "pause-listed" (paused if the new list names it, else cancelled). docs/design/evidence/list-finish-or-cancel.md §3
 */
export const BUILD = { rank: "bands", onMessage: "begins", limit: "cwnd", twice: "timer" };
export const SPEC = { rank: "fifo", onMessage: "waits", limit: 64_000, twice: "again", stale: "finish" };

class Quic {
  constructor(link, start = {}) {
    Object.assign(this, { link, cwnd: start.cwnd ?? link.cwnd, ssthresh: link.cwnd, streams: [], inFlight: 0, written: 0, acked: 0, wire: [], acks: [], lost: [], lastDeparture: 0, lastCut: -Infinity, srtt: start.srtt ?? link.srtt ?? 2 * link.oneWay, minRtt: 2 * link.oneWay, seq: 0, packets: 0, tokens: 0, resetSent: 0 });
  }
  unsent(ahead = false) {
    return this.streams.reduce((n, s) => n + (ahead && s.paused ? 0 : s.written - s.sent), 0);
  }
  /** quinn's `SendStream::reset`: the unsent bytes are dropped and their room in the send window given back. */
  reset(s) {
    this.written -= s.written - s.sent;
    s.written = s.sent;
    s.reset = true;
    this.resetSent += s.sent;
    if (s.acked === s.sent) this.streams.splice(this.streams.indexOf(s), 1);
  }
  /** `link.count` "segments": quinn-proto 0.11.19's `buffered()`, a write's bytes kept until the acknowledged prefix passes
   * its end, a reset stream's given back; otherwise byte for byte. docs/design/evidence/list-under-way-limit.md §7 */
  room() {
    const window = this.link.window ?? SEND_WINDOW;
    if (this.link.count !== "segments") return window - (this.written - this.acked);
    return window - this.streams.reduce((n, s) => n + (s.reset ? 0 : s.written - s.freed), 0);
  }
  open(frame, size, priority) {
    const s = { id: this.seq++, frame, size, priority, written: 0, sent: 0, acked: 0, rttAtWrite: this.srtt, next: 0, retx: [], ackedRanges: [], prefix: 0, ends: [], freed: 0 };
    this.streams.push(s);
    return s;
  }
  /** Each write is one segment; with `link.piece`, the frame is handed over in pieces of that many bytes, one segment each. */
  write(s, bytes) {
    let n = 0;
    for (;;) {
      const piece = this.link.piece ? this.link.piece - (s.written % this.link.piece) : Infinity;
      const k = Math.min(bytes - n, s.size - s.written, this.room(), piece);
      if (k <= 0) return n;
      s.written += k;
      this.written += k;
      s.ends.push(s.written);
      n += k;
      if (!this.link.piece) return n;
    }
  }
  /** quinn's `SendBuffer::ack`: the acknowledged prefix grows only from the base, and a segment is freed once it passes its end. */
  ack(s, range) {
    s.ackedRanges.push(range);
    s.ackedRanges.sort((x, y) => x[0] - y[0]);
    while (s.ackedRanges.length && s.ackedRanges[0][0] <= s.prefix) s.prefix = Math.max(s.prefix, s.ackedRanges.shift()[1]);
    while (s.ends.length && s.ends[0] <= s.prefix) s.freed = s.ends.shift();
  }
  /** Highest priority first, the older stream first at a tie; paced as quinn paces, 5/4 of the window a round trip. */
  send(t) {
    const rate = (1.25 * this.cwnd) / this.srtt;
    this.tokens = Math.min(this.tokens + rate, Math.max(10 * PACKET, 2 * rate));
    while (this.inFlight < this.cwnd && this.tokens >= PACKET) {
      let s = null;
      for (const c of this.streams) if (c.sent < c.written && (!s || c.priority > s.priority)) s = c;
      if (!s) return;
      const n = Math.min(PACKET, s.written - s.sent);
      const ranges = [];
      for (let left = n; left > 0; ) {
        const r = s.retx[0] ?? [s.next, Infinity];
        const k = Math.min(left, r[1] - r[0]);
        ranges.push([r[0], r[0] + k]);
        if (!s.retx.length) s.next += k;
        else if ((r[0] += k) === r[1]) s.retx.shift();
        left -= k;
      }
      s.sent += n;
      this.inFlight += n;
      this.tokens -= n;
      this.lastDeparture = Math.max(t, this.lastDeparture) + n / this.link.rate;
      this.wire.push({ s, n, ranges, k: this.packets++, sentAt: t, at: this.lastDeparture + this.link.oneWay });
    }
  }
}

/** The build's planner (`planner.rs` `walk_step`, `open_frames.rs`) or the spec's §4, and today's fill and asks. */
class Server {
  constructor(quic, rules, frameBytes) {
    Object.assign(this, { quic, rules, frameBytes, channel: [], inHand: [], walk: [], wants: 0, place: 0, fifo: 0, fill: null, asks: 0, fills: 0, paused: 0, cancels: 0 });
    this.open = new Set();
    this.delivered = new Map();
    this.writtenOnce = new Set();
    this.writing = null;
    this.sleepUntil = 0;
    this.log = [];
  }
  listed() {
    return this.wants > 0;
  }
  bound() {
    const { limit } = this.rules;
    const q = this.quic;
    if (typeof limit !== "object") return q.unsent(true) >= (limit === "cwnd" ? q.cwnd : limit);
    return (limit.unsent !== undefined && q.unsent(true) >= limit.unsent)
      || (limit.frames !== undefined && q.streams.length >= limit.frames)
      || (limit.bytes !== undefined && q.streams.reduce((n, s) => n + s.size, 0) >= limit.bytes)
      || (limit.rate !== undefined && q.written - q.acked >= Math.max((limit.rate * q.inFlight * q.minRtt) / q.srtt, limit.unsent ?? 0));
  }
  skip(f) {
    if (this.rules.twice === "again") return this.writtenOnce.has(f);
    if (this.rules.twice === "acked") return this.open.has(f);
    return this.open.has(f) || this.delivered.has(f);
  }
  take(msg) {
    if (msg.kind === "want") {
      if (this.rules.twice === "timer") for (const [f, at] of this.delivered) if (this.t - at.t >= at.rtt) this.delivered.delete(f);
      for (const f of msg.again ?? []) this.writtenOnce.delete(f);
      this.wants += 1;
      this.place = 0;
      this.walk = msg.inQuic ? msg.order.filter((f) => !msg.inQuic.has(f)) : [...msg.order];
      this.fill = null;
      this.stale(msg.order);
    } else if (msg.kind === "fill") {
      this.fill = { next: msg.from, to: msg.to, served: new Set() };
    } else if (msg.kind === "ask") {
      this.fill = null;
      return msg.frame;
    }
    return null;
  }
  stale(order) {
    if (!this.rules.stale || this.rules.stale === "finish") return;
    for (const s of [...this.quic.streams]) {
      if (s.reset || s.frame === order[0] || s.sent === s.size) continue;
      if (this.rules.stale === "pause" || (this.rules.stale === "pause-listed" && order.includes(s.frame))) {
        s.paused = true;
        s.priority = -(2 ** 29) - this.paused++;
        continue;
      }
      this.quic.reset(s);
      this.writtenOnce.delete(s.frame);
      this.open.delete(s.frame);
      if (this.writing === s) this.writing = null;
      this.cancels += 1;
    }
  }
  resume(f) {
    for (const s of this.quic.streams) if (s.frame === f && s.paused) (s.paused = false), (s.priority = 2 ** 30 - this.fifo++);
  }
  /** `planner.rs` `next`: the asks in hand first, then the fill, then the walk. Under §4 every message arrived is read
   * first, so the newest list decides; the build took eight in hand. */
  next() {
    const inHand = this.rules.onMessage === "waits" ? Infinity : CHANNEL;
    while (this.inHand.length < inHand && this.channel.length) this.inHand.push(this.channel.shift());
    for (;;) {
      if (!this.inHand.length) {
        if (this.fill) {
          while (this.fill.next <= this.fill.to && this.fill.served.has(this.fill.next)) this.fill.next++;
          if (this.fill.next <= this.fill.to) return { frame: this.fill.next++, priority: -this.fills++ };
          this.fill = null;
        }
        while (this.walk.length) {
          const f = this.walk.shift();
          const place = this.place++;
          if (this.skip(f)) {
            this.resume(f);
            continue;
          }
          return { frame: f, priority: this.rules.rank === "bands" ? this.wants * 1024 - Math.min(place, 1023) : 2 ** 30 - this.fifo++ };
        }
      }
      const msg = this.inHand.shift();
      if (!msg) return null;
      const asked = this.take(msg);
      if (asked !== null) return { frame: asked, priority: 2 ** 31 - 1 - this.asks++ };
    }
  }
  /** One turn of `server.rs` `steps`, as far as it goes at time `t`. */
  run(t) {
    this.t = t;
    for (;;) {
      if (this.writing) {
        const s = this.writing;
        this.quic.write(s, s.size - s.written);
        if (s.written < s.size) return;
        this.writing = null;
      }
      if (t < this.sleepUntil) return;
      if ((this.listed() || this.rules.limit !== "cwnd") && this.bound()) {
        if (!this.channel.length) return void (this.sleepUntil = t + 1);
        const msg = this.channel.shift();
        // Pausing or cancelling acts on a list as it arrives, not when the limit next lets a frame be written.
        if (msg.kind === "want" && this.rules.stale && this.rules.stale !== "finish") this.take(msg);
        else this.inHand.push(msg);
        if (this.rules.onMessage === "waits") continue;
      }
      const step = this.next();
      if (!step) {
        if (!this.channel.length) return;
        this.inHand.push(this.channel.shift());
        continue;
      }
      if (this.fill) this.fill.served.add(step.frame);
      this.open.add(step.frame);
      this.writtenOnce.add(step.frame);
      this.writing = this.quic.open(step.frame, this.frameBytes(step.frame), step.priority);
      this.log.push({ t, frame: step.frame, unsent: this.quic.unsent() });
    }
  }
  deliver(s, t) {
    this.open.delete(s.frame);
    this.delivered.set(s.frame, { t, rtt: s.rttAtWrite });
  }
}

/**
 * The page: the product's controller and store, and the downloader's two paths, the list's `sendWant` and today's asks and
 * runs (`serveWant`), written from `downloader.js` without its cache, decoders or survival.
 */
class Page {
  constructor({ frames, budget, list, send, t }) {
    Object.assign(this, { list, send, records: new Map(), wanted: new Set(), ended: new Set(), asksInFlight: new Set(), listSent: [], received: new Set(), againSent: new Set(), landed: [], shown: [] });
    this.order = [];
    const meta = { frameCount: frames, width: 1, height: 1, bitsStored: 16 };
    this.controller = new Controller({ meta, decode: Infinity, budget, paint: async () => ({ drawn: clock.t }), emit: (type, e) => type === "shown" && this.shown.push({ i: e.i, t: clock.t }), size: () => ({}) });
    this.controller.store.link({ want: (misses, decoded) => this.setWant(misses, decoded) }, []);
    void t;
  }
  setWant(misses, decoded) {
    this.order = misses.slice(0, decoded);
    this.serveWant();
  }
  held(i) {
    return this.records.has(i) && this.records.get(i) !== "wire";
  }
  serveWant() {
    const wire = this.order.filter((i) => !this.held(i) && !this.controller.store.has(i));
    if (this.list) return this.sendWant(wire);
    const [head] = wire;
    if (head === undefined) return;
    if (this.asksInFlight.size === 0) this.forgetEnded();
    if (this.wanted.size) {
      if (head === Math.min(...this.wanted)) return;
      for (const i of this.wanted) this.ended.add(i);
      this.wanted.clear();
    }
    if (this.ended.delete(head)) this.records.delete(head);
    const unsent = wire.filter((i) => !this.records.has(i));
    let inRun = 1;
    while (unsent[inRun] === unsent[inRun - 1] + 1) inRun++;
    const owed = this.asksInFlight.size;
    if (owed === 0 && this.ended.size === 0 && unsent[0] === head && inRun >= ASK_DEPTH) {
      for (const i of unsent.slice(0, inRun)) (this.records.set(i, "wire"), this.wanted.add(i));
      return this.send({ kind: "fill", from: unsent[0], to: unsent[inRun - 1] });
    }
    for (const i of unsent.slice(0, Math.max(0, ASK_DEPTH - owed))) {
      this.records.set(i, "wire");
      this.asksInFlight.add(i);
      this.send({ kind: "ask", frame: i });
    }
  }
  /** `downloader.js` `sendWant`: the want's frames not held, whenever they change but by landing. */
  sendWant(wire) {
    const owed = this.listSent.filter((i) => this.wanted.has(i));
    if (owed.length === wire.length && owed.every((i, k) => i === wire[k])) return;
    for (const i of this.wanted) if (!wire.includes(i)) this.wanted.delete(i);
    for (const i of wire) (this.records.has(i) || this.records.set(i, "wire"), this.wanted.add(i));
    this.listSent = wire;
    const again = wire.filter((i) => this.received.has(i) && !this.againSent.has(i));
    for (const i of again) this.againSent.add(i);
    this.send({ kind: "want", order: wire, again });
  }
  /** `downloader.js` `forgetEnded`: an ended run's frames still on the wire lose their record, so they are asked again. */
  forgetEnded() {
    for (const i of this.ended) if (this.records.get(i) === "wire") this.records.delete(i);
    this.ended.clear();
  }
  land(i, bytes, t) {
    this.landed.push({ i, t, bytes });
    // `downloader.js` `landed`: a frame with no record on the wire, a late copy of an ended run's, is dropped.
    if (this.records.get(i) !== "wire") return;
    if (this.asksInFlight.has(i)) this.forgetEnded();
    this.received.add(i);
    this.againSent.delete(i);
    this.wanted.delete(i);
    this.asksInFlight.delete(i);
    this.ended.delete(i);
    this.records.delete(i);
    this.controller.take({ frameIndex: i, info: { exact: true }, ack: () => {} });
    this.serveWant();
  }
}

/** A packet's share for loss, from its order on the link alone. */
function lost(k) {
  let x = Math.imul(k ^ (k >>> 16), 0x45d9f3b);
  x = Math.imul(x ^ (x >>> 16), 0x45d9f3b);
  return ((x ^ (x >>> 16)) >>> 0) / 2 ** 32;
}

/**
 * One visit. `path` as the rig's cells have it (`lab/want-message/run.mjs` CELLS): a step is a frame or a burst of frames
 * `gap` ms apart, the next step `dwell` ms after the last one's frame is held. `held` frames are in the store at the start
 * and the link idle, its window `link.cwnd`; `fromDial` starts at the dial instead, from 10 packets, the path `afterMs` later.
 * `change` acts at the path's middle shown step: "drop", the rate to a fifth (a link that `follows` takes its window down
 * with it ten round trips later, as a short-queue controller does); "rtt", the one-way delay × 3. `link.loss` loses that
 * share of packets, the same packets by their order in every arm, found a round trip and an eighth later; a `cubic` link
 * cuts its window to 0.7 at most once a round trip and grows back one packet a window.
 */
export function visit({ link: given, rules, list, frames, frameBytes, budget, held = [], path, gap = 0, dwell = 100, afterMs = 0, fromDial = false, untilMs = 60_000, change = null }) {
  clock.t = 0;
  const link = { ...given };
  const quic = new Quic(link, fromDial ? { cwnd: 10 * PACKET, srtt: 2 * link.oneWay } : {});
  const server = new Server(quic, rules, frameBytes);
  const up = [];
  let lists = 0;
  const page = new Page({ frames, budget, list, send: (m) => (up.push({ ...m, at: clock.t + link.oneWay }), (lists += m.kind === "want"), 0) });
  for (const i of held) page.controller.take({ frameIndex: i, info: { exact: true }, ack: () => {} });
  page.landed.length = 0;
  for (const i of held) page.received.add(i);
  if (list && !fromDial) server.wants = 1;
  for (const i of held) (server.writtenOnce.add(i), server.delivered.set(i, { t: -3000, rtt: 2 * link.oneWay }));
  if (fromDial) page.controller.show(0);
  const steps = path.map((s) => [s].flat());
  const waits = [];
  let next = { at: afterMs, step: 0, k: 0 };
  let waiting = null;
  let arrivedBytes = 0;
  let idleMs = 0;
  let peakHeld = 0;
  let linkIdleMs = 0;
  let underWayAtStop = null;
  let shows = 0;
  let follow = null;
  const showsInAll = steps.flat().length;
  const seen = [];
  for (let t = 0; t <= untilMs; t++) {
    clock.t = t;
    while (quic.wire.length && quic.wire[0].at <= t) {
      const p = quic.wire.shift();
      if (link.loss && lost(p.k) < link.loss) {
        quic.lost.push({ p, at: t + link.oneWay + quic.srtt / 8 });
        continue;
      }
      p.s.arrived = (p.s.arrived ?? 0) + p.n;
      arrivedBytes += p.n;
      quic.acks.push({ p, at: t + (link.ackDelay ?? 0) + link.oneWay });
      if (p.s.arrived === p.s.size) seen.push({ s: p.s, at: t + (link.seen ?? 0) });
    }
    while (seen.length && seen[0].at <= t) {
      const { s } = seen.shift();
      page.land(s.frame, s.size, t);
    }
    for (const l of quic.lost.filter((l) => l.at <= t)) {
      quic.lost.splice(quic.lost.indexOf(l), 1);
      quic.inFlight -= l.p.n;
      l.p.s.sent -= l.p.n;
      l.p.s.retx.push(...l.p.ranges);
      l.p.s.retx.sort((x, y) => x[0] - y[0]);
      if (link.cubic && t - quic.lastCut > quic.srtt) (quic.cwnd = quic.ssthresh = Math.max(0.7 * quic.cwnd, 2 * PACKET)), (quic.lastCut = t);
    }
    if (follow !== null && t >= follow) (link.cwnd /= 5), (quic.cwnd = Math.min(quic.cwnd, link.cwnd)), (follow = null);
    while (quic.acks.length && quic.acks[0].at <= t) {
      const { p } = quic.acks.shift();
      quic.inFlight -= p.n;
      quic.acked += p.n;
      p.s.acked += p.n;
      for (const r of p.ranges) quic.ack(p.s, r);
      quic.srtt = 0.875 * quic.srtt + 0.125 * (t - p.sentAt);
      quic.minRtt = Math.min(quic.minRtt, t - p.sentAt);
      if (quic.cwnd < link.cwnd) quic.cwnd = Math.min(link.cwnd, quic.cwnd + (quic.cwnd < quic.ssthresh ? p.n : (p.n * PACKET) / quic.cwnd));
      if (p.s.acked === p.s.size || (p.s.reset && p.s.acked === p.s.sent)) {
        server.deliver(p.s, t);
        quic.streams.splice(quic.streams.indexOf(p.s), 1);
      }
    }
    // "acked": a list passes over the frames in quinn when it arrives, however late the loop reads it.
    while (up.length && up[0].at <= t) server.channel.push({ ...up.shift(), inQuic: rules.twice === "acked" ? new Set(server.open) : null });
    if (waiting && page.controller.store.has(waiting.i)) {
      waits.push({ ...waiting, wait: t - waiting.at });
      next = waiting.step + 1 < steps.length ? { at: t + dwell, step: waiting.step + 1, k: 0 } : null;
      waiting = null;
    }
    if (next && t >= next.at) {
      const burst = steps[next.step];
      if (change && shows === Math.floor(showsInAll / 2)) {
        if (change === "drop") {
          link.rate /= 5;
          if (link.follows) follow = t + 10 * quic.srtt;
          // What waits in the network's queue leaves at the new rate too.
          for (const p of quic.wire) if (p.at - link.oneWay > t) p.at = t + (p.at - link.oneWay - t) * 5 + link.oneWay;
          quic.lastDeparture = t + Math.max(0, quic.lastDeparture - t) * 5;
        }
        if (change === "rtt") link.oneWay *= 3;
      }
      shows++;
      page.controller.show(burst[next.k]);
      if (next.k + 1 < burst.length) next = { ...next, at: t + gap, k: next.k + 1 };
      else {
        waiting = { i: burst[next.k], at: t, step: next.step };
        next = null;
        if (waiting.step === steps.length - 1) underWayAtStop = quic.written - quic.acked;
        if (page.controller.store.has(waiting.i)) (waits.push({ ...waiting, wait: 0 }), (next = waiting.step + 1 < steps.length ? { at: t + dwell, step: waiting.step + 1, k: 0 } : null), (waiting = null));
      }
    }
    server.run(t);
    quic.send(t);
    peakHeld = Math.max(peakHeld, quic.written - quic.acked);
    // Promise 2: the buffer empty while the list has a frame to write and the send window room for it.
    if (server.listed() && quic.unsent() === 0 && quic.room() > 0 && server.walk.some((f) => !server.skip(f))) idleMs++;
    // The link idle, nothing in quinn to send, while the page wants a frame not under way or the server holds one's rest.
    if (quic.lastDeparture <= t && quic.unsent() === 0 && (server.writing || page.order.some((i) => !page.controller.store.has(i) && !quic.streams.some((s) => s.frame === i)))) linkIdleMs++;
    if (!next && !waiting && !seen.length && !quic.wire.length && !quic.lost.length && !quic.streams.length && !server.writing && t > afterMs) break;
  }
  const neededBytes = [...new Set(page.landed.map((f) => f.i))].reduce((n, i) => n + frameBytes(i), 0);
  const twice = page.landed.length - new Set(page.landed.map((f) => f.i)).size;
  return { landed: page.landed, waits, writes: server.log, lists, bytesPerByteNeeded: arrivedBytes / neededBytes, idleMs, linkIdleMs, underWayAtStop, twice, cancels: server.cancels, resetBytes: quic.resetSent, peakHeld, stuck: waiting?.i ?? null };
}
