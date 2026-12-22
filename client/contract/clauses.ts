/**
 * The clauses themselves, written against a Rig so the same checks drive every client:
 * both clients in Node (run.ts) and the downloader in a browser (downloader-rig.ts).
 * docs/CLIENTS.md says why; the rows are docs/ARCHITECTURE.md §Capabilities.
 */
import { pinnedHash } from "./fake-transport.ts";
import { RESTARTED, until } from "./rig-util.ts";

export type ConformantFrame = {
  frameIndex: number;
  bytes: Uint8Array;
  timing: { askMs: number; lastChunkMs: number };
};

export type ConformantSession = {
  /** `onHead` runs once the frame's envelope head is read, before its body; the downloader's rig takes none. */
  requestFrame(frameIndex: number, onHead?: () => void): Promise<ConformantFrame>;
  fillFrames(
    from: number,
    to: number,
    onFrame: (f: ConformantFrame) => void,
    onError?: (frameIndex: number, reason: string) => void,
  ): number;
  /** Absent on the downloader, which ends no stream of its own. */
  endStream?(): Promise<void>;
  /** Only the sessions own a ring; the downloader's rig leaves it out. client/contract/ring.ts */
  releaseWireBuffer?(buffer: ArrayBuffer): void;
  stats(): { inFlight: number; mediaReads?: number };
  /** WebTransport's TypeScript session alone. docs/CLIENTS.md §The seam */
  stopFrames?(keep: (frameIndex: number) => boolean): number[];
  close(): void;
};

/** What a session's `connect` takes. docs/CLIENTS.md §The seam */
export type ConnectOptions = {
  wireBuffers?: number;
  dialMs?: number;
  fill?: {
    from: number;
    to: number;
    onFrame: (f: ConformantFrame) => void;
    onError: (frameIndex: number, reason: string) => void;
  };
};

/** Drives the fake wire; async because the downloader's fake lives in another thread. */
export type FakeHandle = {
  pushFrame(index: number, codestream: Uint8Array): Promise<void>;
  pushOnOneStream(frames: [number, Uint8Array][]): Promise<void>;
  pushTruncatedFrame(index: number, codestream: Uint8Array, sent: number): Promise<void>;
  trickleFrame(index: number, codestream: Uint8Array, chunks: number, everyMs: number): Promise<void>;
  serverClose(closeCode?: number, reason?: string, endStreams?: boolean): Promise<void>;
  controlMessages(): Promise<{ op: string }[]>;
  didClose(): Promise<boolean>;
};

export type Rig = {
  name: string;
  /** An ask after a closure: the sessions fail it, the downloader re-dials and serves it. */
  closure: "fail" | "redial";
  open(): Promise<ConformantSession>;
  /** Addresses the transport most recently dialled in the current open's world. */
  fake(): FakeHandle;
  dialsSinceOpen(): Promise<number>;
  /** Set where one ordered stream carries every frame, as a WebSocket does: a clause about
   *  independent delivery reports itself here by name instead of passing. docs/ARCHITECTURE.md */
  oneStream?: (what: string) => void;
};

/** A session's own rig: its `connect` options, and what the dial handed the global constructor. */
export type SessionRig = Rig & {
  dial(certHash: string, options: ConnectOptions): Promise<ConformantSession>;
  /** The next dial's `ready` never settles. */
  hangNextDial(): void;
  /** The next dial is accepted, then closed with the refusal `code` and `reason` of docs/WIRE.md §Refusing a series. */
  refuseNextDial(code: number, reason: string): void;
  dialUrl(): string;
  /** The options the latest dial gave `new WebTransport`. */
  dialOptions(): { serverCertificateHashes?: unknown[] } | undefined;
  /** `FakeTransport.pushUnreadableFrame` on the latest dial. */
  pushUnreadableFrame(index: number): () => boolean;
  /** `FakeTransport.pushFrameInFlight` on the latest dial. */
  pushFrameInFlight(index: number, codestream: Uint8Array): () => boolean;
  /** A clause the session's surface does not offer reports itself here. */
  lacks?: (what: string) => void;
  /** Set where the carrier cannot pin a certificate, as a WebSocket cannot: the pinning clause reports itself here. */
  cannotPin?: (what: string) => void;
};

export type Check = (cond: boolean, what: string) => void;

const enc = new TextEncoder();
const CERT = "ab".repeat(32);
const text = (f: ConformantFrame | null) => (f ? new TextDecoder().decode(f.bytes) : "");

const settle = () => new Promise((r) => setTimeout(r, 30));

/**
 * Wait a bounded time for a frame. A frame that never arrives must fail its own check by name;
 * awaiting it raw instead takes the process down at FRAME_TIMEOUT_MS with nothing counted.
 */
function within<T>(p: Promise<T>, ms = 500): Promise<T | null> {
  return Promise.race([
    p.catch(() => null),
    new Promise<null>((r) => setTimeout(() => r(null), ms)),
  ]);
}


const untilDials = (rig: Rig, n: number) => until(async () => (await rig.dialsSinceOpen()) >= n, 3000);

/** Timestamps must be real values, not the zeros a missing clock hands back in a worker. */
async function workerSafe(rig: Rig, check: Check) {
  const s = await rig.open();
  const pending = s.requestFrame(3);
  await settle();
  await rig.fake().pushFrame(3, enc.encode("frame-three"));
  const f = await within(pending);
  check(f !== null, `${rig.name}: the asked frame arrives`);
  if (f === null) return s.close();

  check(f.frameIndex === 3, `${rig.name}: frame index round-trips`);
  check(f.timing.askMs > 0, `${rig.name}: askMs is a real clock reading, not 0`);
  check(f.timing.lastChunkMs > 0, `${rig.name}: lastChunkMs is a real clock reading, not 0`);
  check(f.timing.lastChunkMs >= f.timing.askMs, `${rig.name}: the frame arrives at or after the ask`);
  s.close();
}

/** A fill can be stopped without ending the session: the ask goes out and the session survives. */
async function cancellable(rig: Rig, check: Check) {
  const s = await rig.open();
  if (!s.endStream) return s.close();
  const t = rig.fake();
  s.fillFrames(0, 4, () => {});
  await settle();
  await s.endStream();
  await settle();

  const ops = (await t.controlMessages()).map((m) => m.op);
  check(ops.includes("stream_frames"), `${rig.name}: the fill was asked for`);
  check(ops.includes("end_stream"), `${rig.name}: end_stream was sent`);
  check(!(await t.didClose()), `${rig.name}: cancelling a fill does not close the session`);

  const after = s.requestFrame(9);
  await settle();
  await t.pushFrame(9, enc.encode("after-cancel"));
  const f = await within(after);
  check(text(f) === "after-cancel", `${rig.name}: the session still serves a frame after a cancel`);
  s.close();
}

/** `endStream()` is a promise, so a `.catch` chained on it cannot throw. */
async function endStreamIsAPromise(rig: Rig, check: Check) {
  const s = await rig.open();
  if (!s.endStream) return s.close();
  s.fillFrames(0, 1, () => {});
  await settle();
  let threw = "";
  try {
    await s.endStream().catch(() => {});
  } catch (e) {
    threw = String((e as Error)?.message ?? e);
  }
  check(threw === "", `${rig.name}: endStream() returns a promise, so a .catch on it cannot throw (${threw || "it did not"})`);
  s.close();
}

/** A frame's buffer crosses a worker boundary as a move, and takes no sibling with it. */
async function transferable(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  const a = s.requestFrame(1);
  const b = s.requestFrame(2);
  await settle();
  await t.pushOnOneStream([
    [1, enc.encode("frame-one")],
    [2, enc.encode("frame-two")],
  ]);
  const [f1, f2] = await Promise.all([within(a), within(b)]);
  check(f1 !== null && f2 !== null, `${rig.name}: both frames of a shared stream arrive`);
  if (f1 === null || f2 === null) {
    s.close();
    return;
  }

  const buf = f1.bytes.buffer as ArrayBuffer;
  check(buf.byteLength > 0, `${rig.name}: the frame arrives with a live buffer`);
  structuredClone(buf, { transfer: [buf] });
  check(buf.byteLength === 0, `${rig.name}: transferring the buffer detaches it — a move, not a copy`);
  check(
    f2.bytes.length > 0 && text(f2) === "frame-two",
    `${rig.name}: transferring one frame does not detach another delivered beside it`,
  );
  s.close();
}

/** After a closure the sessions fail the ask; the downloader re-dials and serves it. Both at once. */
async function askAfterClose(rig: Rig, check: Check, s: ConformantSession, index: number, what: string) {
  const t0 = Date.now();
  if (rig.closure === "fail") {
    let rejected = false;
    try {
      await s.requestFrame(index);
    } catch {
      rejected = true;
    }
    check(rejected, `${rig.name}: a request against a closed session fails (${what})`);
    // Generous under load; the claim is "not FRAME_TIMEOUT_MS", and 15 s still fails it.
    check(Date.now() - t0 < 5000, `${rig.name}: at once, not at FRAME_TIMEOUT_MS (${what})`);
    return;
  }
  const dials = await rig.dialsSinceOpen();
  const p = s.requestFrame(index);
  const dialed = await untilDials(rig, dials + 1);
  check(dialed, `${rig.name}: an ask after a closure dials afresh (${what})`);
  if (!dialed) return;
  await rig.fake().pushFrame(index, enc.encode("after-close"));
  const f = await within(p, 2000);
  check(text(f) === "after-close", `${rig.name}: and is served on the new session (${what})`);
  // Generous under load; the claim is "not FRAME_TIMEOUT_MS", and 15 s still fails it.
  check(Date.now() - t0 < 5000, `${rig.name}: at once, not at FRAME_TIMEOUT_MS (${what})`);
}

/** A fake that never answers must fail one check by name, not throw the clause's rest away. */
async function serverGone(rig: Rig, check: Check, what: string, endStreams?: boolean): Promise<boolean> {
  const sent = rig.fake().serverClose(7, "server went away", endStreams);
  const took = await Promise.race([
    sent.then(() => true, () => false),
    new Promise<boolean>((r) => setTimeout(() => r(false), 3000)),
  ]);
  if (!took) check(false, `${rig.name}: the fake took the server's close (${what})`);
  return took;
}

/** A closed session is noticed at once; a live one still owes the frame its full timeout. */
async function noticesClose(rig: Rig, check: Check) {
  const closedFirst = await rig.open();
  if (await serverGone(rig, check, "closed before the ask")) {
    await settle();
    await askAfterClose(rig, check, closedFirst, 1, "closed before the ask");
  }
  closedFirst.close();

  const closedDuring = await rig.open();
  const inFlight = closedDuring.requestFrame(2);
  await settle();
  const t1 = Date.now();
  if (await serverGone(rig, check, "closed with an ask in flight")) {
    let woke = false;
    try {
      await inFlight;
    } catch {
      woke = true;
    }
    check(woke, `${rig.name}: a request in flight when the session closes is woken`);
    check(Date.now() - t1 < 5000, `${rig.name}: it is woken at once, not left to time out`);
  }
  closedDuring.close();

  // `closed` alone, with the media stream left open: the session object is the signal.
  const quietClose = await rig.open();
  if (await serverGone(rig, check, "closed with the stream left open", false)) {
    await settle();
    await askAfterClose(rig, check, quietClose, 4, "closed with the stream left open");
  }
  quietClose.close();

  // The timeout's own case: still alive, frame never arrives. It must NOT fail fast.
  const live = await rig.open();
  const pending = live.requestFrame(3);
  let early: unknown = null;
  pending.catch((e) => (early = e));
  await new Promise((r) => setTimeout(r, 300));
  check(early === null, `${rig.name}: a live session still owes the frame its full timeout`);
  live.close();
}

/** The per-frame mode needs independent streams; one ordered stream has the shared mode alone. */
function streamModes(rig: Rig, what: string): ("shared" | "per-frame")[] {
  if (!rig.oneStream) return ["shared", "per-frame"];
  rig.oneStream(`${rig.name}: ${what}, per-frame mode`);
  return ["shared"];
}

/** A fill arrives either as one stream carrying many frames or as a stream per frame. */
async function bothStreamModes(rig: Rig, check: Check) {
  for (const mode of streamModes(rig, "every frame of a fill arrives in the order asked")) {
    const s = await rig.open();
    const t = rig.fake();
    const want = [0, 1, 2];
    const pending = want.map((i) => s.requestFrame(i));
    await settle();
    const frames = want.map((i) => [i, enc.encode(`frame-${i}`)] as [number, Uint8Array]);
    if (mode === "shared") await t.pushOnOneStream(frames);
    else for (const [i, c] of frames) await t.pushFrame(i, c);
    const got = await Promise.all(pending.map((p) => within(p)));
    check(
      got.every((f, k) => f !== null && text(f) === `frame-${want[k]}`),
      `${rig.name}: every frame of a ${mode} fill arrives, in the order asked`,
    );
    s.close();
  }
}

/** `stats` counts what is outstanding, and lets it go when the frame lands. */
async function reportsStats(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  check(s.stats().inFlight === 0, `${rig.name}: a fresh session has nothing in flight`);
  const a = s.requestFrame(1);
  const b = s.requestFrame(2);
  await settle();
  check(s.stats().inFlight === 2, `${rig.name}: stats counts both outstanding asks`);
  await t.pushFrame(1, enc.encode("one"));
  await within(a);
  check(s.stats().inFlight === 1, `${rig.name}: a delivered frame leaves the count`);
  await t.pushFrame(2, enc.encode("two"));
  await within(b);
  check(s.stats().inFlight === 0, `${rig.name}: the count returns to zero`);
  s.close();
}

/** A session opened at load serves an ask made later without dialling a second time. */
async function oneDialServesLaterAsks(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  check((await rig.dialsSinceOpen()) === 1, `${rig.name}: connecting dials once`);
  await settle();
  const f = s.requestFrame(7);
  await settle();
  await t.pushFrame(7, enc.encode("late-ask"));
  const late = await within(f);
  check(text(late) === "late-ask", `${rig.name}: an ask long after the dial is served`);
  check((await rig.dialsSinceOpen()) === 1, `${rig.name}: serving it dials no second transport`);
  s.close();
}

/**
 * A fill pushed as it lands: every frame reaches the callback once and in order, none variants a
 * waiter, in both stream modes; an ask during it keeps its own promise; endStream() drops the rest.
 */
async function pushedFill(rig: Rig, check: Check) {
  for (const mode of streamModes(rig, "a pushed fill lands once, in order")) {
    const s = await rig.open();
    const t = rig.fake();
    const got: ConformantFrame[] = [];
    s.fillFrames(0, 2, (f) => got.push(f));
    await settle();
    check(s.stats().inFlight === 0, `${rig.name}: a pushed ${mode} fill variants no waiter`);
    // Frame 9 is outside the fill: it must be dropped, not pushed.
    const frames = [0, 1, 2, 9].map((i) => [i, enc.encode(`frame-${i}`)] as [number, Uint8Array]);
    if (mode === "shared") await t.pushOnOneStream(frames);
    else for (const [i, c] of frames) await t.pushFrame(i, c);
    await until(() => got.length >= 3, 1000);
    await settle();
    const order = got.map((f) => f.frameIndex).join();
    check(order === "0,1,2", `${rig.name}: every frame of a pushed ${mode} fill lands once, in order (got ${order})`);
    check(got.every((f) => text(f) === `frame-${f.frameIndex}`), `${rig.name}: pushed ${mode} frames carry their bytes`);
    check(
      got.every((f) => f.timing.askMs > 0 && f.timing.lastChunkMs >= f.timing.askMs),
      `${rig.name}: pushed ${mode} frames carry real timings`,
    );
    s.close();
  }

  const s = await rig.open();
  const t = rig.fake();
  const got: ConformantFrame[] = [];
  s.fillFrames(0, 3, (f) => got.push(f));
  await settle();
  const asked = s.requestFrame(2);
  await settle();
  await t.pushFrame(2, enc.encode("frame-2"));
  const f = await within(asked);
  check(text(f) === "frame-2", `${rig.name}: an ask during a pushed fill is served on its own promise`);
  await settle();
  check(!got.some((g) => g.frameIndex === 2), `${rig.name}: and is not pushed to the fill as well`);
  if (!s.endStream) return s.close();
  await s.endStream();
  await settle();
  await t.pushFrame(3, enc.encode("frame-3"));
  await settle();
  check(!got.some((g) => g.frameIndex === 3), `${rig.name}: after endStream a late fill frame is dropped, not pushed`);
  s.close();
}

/**
 * A uni stream that ends mid-frame has lost that frame: it is named on the fill's refusal path,
 * never delivered, and the whole frame before it still arrives.
 * docs/CLIENTS.md#a-truncated-frame-is-a-failure
 */
async function aTruncatedFrameIsAFailure(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  const got: ConformantFrame[] = [];
  const named: [number, string][] = [];
  s.fillFrames(0, 1, (f) => got.push(f), (i, reason) => named.push([i, reason]));
  await settle();
  await t.pushFrame(0, enc.encode("frame-zero"));
  await until(() => got.length >= 1, 1000);
  await t.pushTruncatedFrame(1, enc.encode("frame-one-and-then-some"), 5);
  await until(() => named.length >= 1, 1000);
  await settle();

  const seen = named.map(([i]) => i).join() || "none";
  check(named.some(([i]) => i === 1), `${rig.name}: the frame a stream cut short is named (${seen})`);
  check(
    named.every(([, r]) => r.includes("truncated")),
    `${rig.name}: with a reason that says so (${named.map(([, r]) => r).join() || "none"})`,
  );
  check(!got.some((f) => f.frameIndex === 1), `${rig.name}: the frame it cut short never arrives`);
  check(
    got.length === 1 && got[0]?.frameIndex === 0,
    `${rig.name}: the whole frame before it still arrives (${got.map((f) => f.frameIndex).join() || "none"})`,
  );
  s.close();
}

/** A session that dies mid-fill names every frame it still owed, each once. */
async function aDeadSessionNamesWhatItOwed(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  const got: ConformantFrame[] = [];
  const named: number[] = [];
  s.fillFrames(0, 2, (f) => got.push(f), (i) => named.push(i));
  await settle();
  await t.pushFrame(0, enc.encode("frame-zero"));
  await until(() => got.length >= 1, 1000);
  if (!(await serverGone(rig, check, "mid-fill"))) return s.close();
  await until(() => named.length >= 2, 1000);
  await settle();

  const owed = [...new Set(named)].sort((a, b) => a - b).join();
  check(owed === "1,2", `${rig.name}: every frame the dead session still owed is named (${owed || "none"})`);
  check(named.length === 2, `${rig.name}: each of them once (${named.join() || "none"})`);
  check(
    got.length === 1 && got[0]?.frameIndex === 0,
    `${rig.name}: the frame that did arrive is not among them (${got.map((f) => f.frameIndex).join() || "none"})`,
  );
  s.close();
}

/** A frame a fill lost and an ask then wants fails with the ask's own reason, not the fill's. */
async function aLaterFailureIsNotTheFillsOne(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  const named: number[] = [];
  s.fillFrames(3, 3, () => {}, (i) => named.push(i));
  await settle();
  await t.pushTruncatedFrame(3, enc.encode("frame-three-and-more"), 4);
  await until(() => named.length >= 1, 1000);
  const asked = s.requestFrame(3).then(() => "delivered", (e) => String(e?.message ?? e));
  await settle();
  if (!(await serverGone(rig, check, "after a lost fill frame"))) return s.close();
  const why = await within(asked, 2000);
  check(why !== null && !why.includes("truncated"), `${rig.name}: a frame the fill lost, asked again, fails with its own reason (${why})`);
  s.close();
}

/** A closed session can be replaced: the next connect serves frames again. */
async function redialsAfterClosure(rig: Rig, check: Check) {
  const first = await rig.open();
  if (await serverGone(rig, check, "before a redial")) {
    await settle();
    if (rig.closure === "fail") {
      await first.requestFrame(1).then(
        () => check(false, `${rig.name}: an ask on the closed session should fail`),
        () => check(true, `${rig.name}: the closed session fails its asks`),
      );
    } else {
      // The downloader re-dials by itself — proven in noticesClose. Here: a fresh client after it.
      await askAfterClose(rig, check, first, 1, "redial");
    }
  }
  first.close();

  const second = await rig.open();
  const t = rig.fake();
  const f = second.requestFrame(5);
  await settle();
  await t.pushFrame(5, enc.encode("after-redial"));
  const again = await within(f);
  check(text(again) === "after-redial", `${rig.name}: a session opened after a closure serves frames again`);
  second.close();
}

/** A frame slow on its own stream holds back no frame on another: delivery is independent. */
async function aSlowFrameHoldsNoOther(rig: Rig, check: Check) {
  if (rig.oneStream) return rig.oneStream(`${rig.name}: a frame slow on its own stream holds no other`);
  const s = await rig.open();
  const order: number[] = [];
  const slow = s.requestFrame(0).then((f) => order.push(f.frameIndex), () => {});
  const fast = s.requestFrame(1).then((f) => order.push(f.frameIndex), () => {});
  await settle();
  await rig.fake().trickleFrame(0, enc.encode("slow".repeat(40)), 5, 100);
  await rig.fake().pushFrame(1, enc.encode("fast"));
  await within(Promise.all([slow, fast]), 2000);
  check(order.join() === "1,0", `${rig.name}: a frame slow on its own stream holds no other (${order.join() || "none"})`);
  s.close();
}

/**
 * A frame is late when its session goes quiet, not when its ask is old: one whose bytes keep coming
 * for longer than FRAME_TIMEOUT_MS still lands — the tail of a burst on a slow link.
 * docs/ARCHITECTURE.md §Detection by the bytes
 */
async function aFrameIsLateOnlyWhenTheSessionGoesQuiet(rig: Rig, check: Check) {
  // A session beside it that never sends: its ask is late at FRAME_TIMEOUT_MS, named so the downloader resumes it.
  const silent = await rig.open();
  const late = silent.requestFrame(0).then(
    () => "delivered",
    (e) => `${e?.name}: ${e?.message ?? e}`,
  );
  const s = await rig.open();
  const asked = s.requestFrame(0).then(
    (f) => text(f),
    (e) => `rejected: ${e?.message ?? e}`,
  );
  await settle();
  // Seventeen chunks a second apart: sixteen seconds of bytes, none more than one apart.
  await rig.fake().trickleFrame(0, enc.encode("slow".repeat(40)), 17, 1000);
  const got = await asked;
  check(got === "slow".repeat(40), `${rig.name}: a frame whose bytes take 16 s lands (${got.slice(0, 60)})`);
  const named = rig.closure === "fail" ? /^FrameTimeoutError: timeout waiting for frame 0/ : /timeout waiting for frame 0/;
  const silence = (await within(late, 2000)) ?? "still waiting";
  check(named.test(silence), `${rig.name}: a frame on a silent session is late at FRAME_TIMEOUT_MS, by name (${silence})`);
  s.close();
  silent.close();
}

/** An asked frame's `onHead` runs once, with its envelope's head read and its body not yet. */
async function onHeadRunsBeforeTheBody(rig: SessionRig, check: Check) {
  const s = await rig.open();
  let heads = 0;
  let headAt = 0;
  const asked = s.requestFrame(0, () => {
    heads += 1;
    headAt = performance.now();
  });
  await settle();
  // Five chunks 100 ms apart: the head is in the first, the body ends 400 ms behind it.
  await rig.fake().trickleFrame(0, enc.encode("slow".repeat(40)), 5, 100);
  const f = await within(asked, 2000);
  const lead = Math.round(performance.now() - headAt);
  check(
    f !== null && heads === 1 && lead >= 300,
    `${rig.name}: onHead runs once, before the body (${heads} heads, ${heads ? lead : "-"} ms ahead of the frame)`,
  );
  s.close();
}

/** An `onHead` that throws fails its own ask with that error, and the stream it was read from keeps reading. */
async function anOnHeadThatThrowsFailsItsAsk(rig: SessionRig, check: Check) {
  const s = await rig.open();
  const thrower = s.requestFrame(0, () => {
    throw new Error("boom");
  }).then(() => "delivered", (e) => String(e?.message ?? e));
  const behind = s.requestFrame(1);
  await settle();
  await rig.fake().pushOnOneStream([0, 1].map((i) => [i, enc.encode(`frame-${i}`)] as [number, Uint8Array]));
  const outcome = (await within(thrower)) ?? "still waiting";
  check(outcome === "frame 0 unavailable: onHead threw: boom", `${rig.name}: an onHead that throws fails its ask with the error (${outcome})`);
  const next = text(await within(behind));
  check(next === "frame-1", `${rig.name}: and the stream it was read from keeps reading (${next || "nothing"})`);
  s.close();
}

/** Call order is wire order: a fill asked while an ask is unsettled reaches the control stream behind it. docs/WIRE.md §An ask during a fill */
async function anAskIsOnTheWireBeforeItReturns(rig: SessionRig, check: Check) {
  const s = await rig.open();
  s.requestFrame(7).catch(() => {});
  s.fillFrames(3, 6, () => {});
  await settle();
  const ops = (await rig.fake().controlMessages()).map((m) => m.op).join();
  check(ops === "request_frame,stream_frames", `${rig.name}: an ask, then a fill, reach the wire in that order (${ops || "nothing"})`);
  s.close();
}

/** A dial whose `ready` never settles is closed at `dialMs` and rejected by name. docs/ARCHITECTURE.md §A dial that never settles */
async function aDialThatNeverSettlesIsClosedAtItsDeadline(rig: SessionRig, check: Check) {
  rig.hangNextDial();
  const t0 = performance.now();
  const outcome = await within(
    rig.dial(CERT, { dialMs: 100 }).then(
      (s) => (s.close(), "connected"),
      (e) => `${e?.name}: ${e?.message ?? e}`,
    ),
    2000,
  );
  const ms = Math.round(performance.now() - t0);
  check(
    outcome?.startsWith("DialTimeoutError: the dial did not settle in 100 ms") === true,
    `${rig.name}: a dial that never settles is rejected at dialMs, by name (${outcome ?? "still pending at 2 s"}, ${ms} ms)`,
  );
  check(await rig.fake().didClose(), `${rig.name}: and the dial it abandoned is closed, not left open`);
}

/** An opening fill rides the dial's URL and is armed at once: served behind the accept, never asked on control. */
async function anOpeningFillRidesTheUrl(rig: SessionRig, check: Check) {
  const got: ConformantFrame[] = [];
  const s = await rig.dial(CERT, { fill: { from: 0, to: 2, onFrame: (f) => got.push(f), onError: () => {} } });
  const url = rig.dialUrl();
  check(url.endsWith("?ask=fill:0-2"), `${rig.name}: an opening fill rides the dial's URL (${url})`);
  await rig.fake().pushOnOneStream([0, 1, 2].map((i) => [i, enc.encode(`frame-${i}`)] as [number, Uint8Array]));
  await until(() => got.length >= 3, 1000);
  await settle();
  const order = got.map((f) => f.frameIndex).join();
  check(order === "0,1,2", `${rig.name}: and every frame of it reaches onFrame, once and in order (${order || "none"})`);
  const ops = (await rig.fake().controlMessages()).map((m) => m.op);
  check(!ops.includes("stream_frames"), `${rig.name}: without being asked on the control stream (${ops.join() || "nothing"})`);
  s.close();
}

/** No hash dials with no `serverCertificateHashes`, so a CA-signed certificate is verified as any page's is; and a
 *  dial pins the hash it is given, never an earlier one. docs/devices.md §4, docs/CLIENTS.md §The seam */
async function anEmptyHashDialsUnpinned(rig: SessionRig, check: Check) {
  if (rig.cannotPin) return rig.cannotPin(`${rig.name}: an empty hash dials unpinned, a hash pins`);
  (await rig.dial("", {})).close();
  const unpinned = rig.dialOptions()?.serverCertificateHashes;
  (await rig.dial(CERT, {})).close();
  const pinned = rig.dialOptions()?.serverCertificateHashes;
  (await rig.dial(RESTARTED, {})).close();
  const repinned = pinnedHash(rig.dialOptions());
  check(unpinned === undefined, `${rig.name}: an empty hash dials with no serverCertificateHashes (${JSON.stringify(unpinned)})`);
  check(pinned?.length === 1, `${rig.name}: a hash is pinned (${pinned?.length ?? "none"})`);
  check(repinned === RESTARTED, `${rig.name}: a second connect pins its own hash, not the first's (${repinned.slice(0, 8) || "none"}…)`);
}

/** `mediaReads` counts the reads of the media streams, one per chunk: what the downloader stamps on each frame. */
async function mediaReadsCountsTheMediaReads(rig: SessionRig, check: Check) {
  const s = await rig.open();
  const before = s.stats().mediaReads;
  const asked = s.requestFrame(0);
  await settle();
  await rig.fake().trickleFrame(0, enc.encode("three-chunks".repeat(4)), 3, 20);
  await within(asked, 1000);
  const after = s.stats().mediaReads;
  check(before === 0 && after === 3, `${rig.name}: mediaReads counts a read per media chunk (${before} before, ${after} after 3)`);
  s.close();
}

/** **An envelope a client cannot read fails its frame and stops its stream alone**: the server
 *  drops the rest of that frame, and the session serves the next ask. docs/WIRE.md#fod-messages */
async function anUnreadableEnvelopeStopsItsStreamAlone(rig: SessionRig, check: Check) {
  if (rig.oneStream) return rig.oneStream(`${rig.name}: an unreadable envelope stops its own stream`);
  const s = await rig.open();
  const why = s.requestFrame(3).then(() => "delivered", (e) => String(e?.message ?? e));
  await settle();
  const cancelled = rig.pushUnreadableFrame(3);
  const said = (await within(why, 1000)) ?? "nothing within 1 s";
  check(said.includes("invalid frame length 2"), `${rig.name}: the unreadable frame fails with its reason (${said})`);
  check(await until(cancelled, 1000), `${rig.name}: its stream is cancelled, so the server stops writing it`);
  const next = s.requestFrame(4);
  await settle();
  await rig.fake().pushFrame(4, enc.encode("frame-four"));
  const got = await within(next, 1000);
  check(got?.frameIndex === 4, `${rig.name}: the next ask is served (${got?.frameIndex ?? "none"})`);
  check(!(await rig.fake().didClose()), `${rig.name}: the session stays open`);
  s.close();
}

/** **A frame the want dropped stops its own stream**: the fill's other frames, an ask in flight and the session go on,
 *  and the stopped frame fails nothing. docs/WIRE.md §A stop on a media stream ends that stream only */
async function aFrameStoppedOnPurposeEndsItsStreamAlone(rig: SessionRig, check: Check) {
  if (rig.oneStream) return rig.oneStream(`${rig.name}: a frame stopped on purpose ends its own stream`);
  const s = await rig.open();
  if (!s.stopFrames) {
    rig.lacks?.(`${rig.name}: a frame stopped on purpose ends its own stream — no stopFrames (docs/CLIENTS.md §The seam)`);
    return s.close();
  }
  const got: number[] = [];
  const named: number[] = [];
  s.fillFrames(3, 5, (f) => got.push(f.frameIndex), (i) => named.push(i));
  const asked = s.requestFrame(9);
  await settle();
  const body = enc.encode("in-flight".repeat(20));
  const [four, five, nine] = [4, 5, 9].map((i) => rig.pushFrameInFlight(i, body));
  await settle();
  const stopped = s.stopFrames((i) => i === 5);
  await settle();
  check(stopped.join() === "4", `${rig.name}: only the refused frame with no ask on it is stopped (${stopped})`);
  check(four() && !five() && !nine(), `${rig.name}: its stream alone is cancelled (4 ${four()}, 5 ${five()}, 9 ${nine()})`);
  await rig.fake().pushFrame(3, enc.encode("three"));
  await settle();
  check(got.join() === "3" && named.length === 0, `${rig.name}: the fill goes on and the stopped frame fails nothing (got ${got}, failed ${named})`);
  check(!(await rig.fake().didClose()), `${rig.name}: the session stays open`);
  asked.catch(() => {});
  s.close();
  await settle();
  check(!named.includes(4), `${rig.name}: the session's end names what the fill still owed, not the stopped frame (${named})`);
}

/** **Only a frame in flight on a stream of its own is stopped**: the WebSocket's one stream carries every frame, so
 *  nothing on it is stopped; on a stream carrying several frames (a mode the server no longer sends) a delivered frame
 *  is no longer stoppable, so its stop cannot cut the next. docs/WIRE.md §A stop on a media stream ends that stream only */
async function onlyAFrameOnItsOwnStreamIsStopped(rig: SessionRig, check: Check) {
  const s = await rig.open();
  if (!s.stopFrames) {
    rig.lacks?.(`${rig.name}: only a frame on its own stream is stopped — no stopFrames (docs/CLIENTS.md §The seam)`);
    return s.close();
  }
  const got: number[] = [];
  s.fillFrames(3, 5, (f) => got.push(f.frameIndex), () => {});
  if (rig.oneStream) {
    await rig.fake().trickleFrame(4, enc.encode("on-the-one-stream".repeat(20)), 4, 40);
    await settle();
    const stopped = s.stopFrames(() => false);
    check(stopped.length === 0, `${rig.name}: nothing on the one stream is stopped (${stopped})`);
    await new Promise((r) => setTimeout(r, 250));
    check(got.join() === "4", `${rig.name}: the frame in flight lands (${got})`);
  } else {
    await rig.fake().pushOnOneStream([[3, enc.encode("three")], [4, enc.encode("four")]]);
    await settle();
    const stopped = s.stopFrames(() => false);
    check(stopped.length === 0 && got.join() === "3,4", `${rig.name}: frames delivered on a shared stream are not stopped (stopped ${stopped}, got ${got})`);
  }
  check(!(await rig.fake().didClose()), `${rig.name}: the session stays open`);
  s.close();
}

/** **A refused series is named by its code and reason**, whichever carrier refused it and
 *  whether the dial or the first ask is what fails: a page tells "not found" from "busy" by them. */
async function aRefusedSeriesIsNamedByItsCode(rig: SessionRig, check: Check) {
  for (const [code, reason] of [[2, "series not found"], [5, "server busy"]] as const) {
    rig.refuseNextDial(code, reason);
    let said = "";
    try {
      const s = await rig.open();
      await s.requestFrame(0).catch((e) => void (said = String(e?.message ?? e)));
      s.close();
    } catch (e) {
      // The WASM client rejects with a string, the TypeScript one with an Error.
      said = String((e as Error)?.message ?? e);
    }
    check(said.includes(`(code ${code}): ${reason}`), `${rig.name}: a refusal with code ${code} is named by it (${said})`);
  }
}

/** The surface a session's own `connect` and reader offer, which the downloader's rig cannot reach. */
export async function runSessionClauses(rig: SessionRig, check: Check): Promise<void> {
  await runEach(rig, check, [
    onHeadRunsBeforeTheBody,
    anOnHeadThatThrowsFailsItsAsk,
    anAskIsOnTheWireBeforeItReturns,
    aDialThatNeverSettlesIsClosedAtItsDeadline,
    anOpeningFillRidesTheUrl,
    anEmptyHashDialsUnpinned,
    mediaReadsCountsTheMediaReads,
    aRefusedSeriesIsNamedByItsCode,
    anUnreadableEnvelopeStopsItsStreamAlone,
    aFrameStoppedOnPurposeEndsItsStreamAlone,
    onlyAFrameOnItsOwnStreamIsStopped,
  ]);
}

export async function runClauses(rig: Rig, check: Check): Promise<void> {
  await runEach(rig, check, [
    workerSafe,
    cancellable,
    endStreamIsAPromise,
    transferable,
    noticesClose,
    bothStreamModes,
    reportsStats,
    oneDialServesLaterAsks,
    redialsAfterClosure,
    pushedFill,
    aTruncatedFrameIsAFailure,
    aDeadSessionNamesWhatItOwed,
    aLaterFailureIsNotTheFillsOne,
    aFrameIsLateOnlyWhenTheSessionGoesQuiet,
    aSlowFrameHoldsNoOther,
  ]);
}

async function runEach<R extends Rig>(rig: R, check: Check, clauses: ((rig: R, check: Check) => Promise<void>)[]) {
  // A clause that throws fails by name and the rest still run — an abort counts nothing.
  for (const clause of clauses) {
    try {
      await clause(rig, check);
    } catch (e) {
      check(false, `${rig.name}: ${clause.name} threw: ${(e as Error)?.message ?? e}`);
    }
  }
}
