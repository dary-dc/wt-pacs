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
  /** The downloader's rig drops `resend`: the downloader chooses its own. docs/WIRE.md §The list */
  want(
    order: [number, number][],
    resend: number[],
    onFrame: (f: ConformantFrame) => void,
    onError?: (frameIndex: number, reason: string) => void,
  ): void;
  /** Only the sessions own a ring; the downloader's rig leaves it out. client/contract/ring.ts */
  releaseWireBuffer?(buffer: ArrayBuffer): void;
  stats(): { mediaReads?: number; closed?: string | null };
  close(): void;
};

/** What a session's `connect` takes. docs/CLIENTS.md §The seam */
export type ConnectOptions = {
  wireBuffers?: number;
  dialMs?: number;
  list?: {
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
  controlMessages(): Promise<{ op: string; order?: [number, number][]; resend?: number[] }[]>;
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
  /** Set where the carrier cannot pin a certificate, as a WebSocket cannot: the pinning clause reports itself here. */
  cannotPin?: (what: string) => void;
};

export type Check = (cond: boolean, what: string) => void;

const enc = new TextEncoder();
const CERT = "ab".repeat(32);
const text = (f: ConformantFrame | null) => (f ? new TextDecoder().decode(f.bytes) : "");

const settle = () => new Promise((r) => setTimeout(r, 30));

/** Wait a bounded time, so a frame that never arrives fails its own check by name. */
function within<T>(p: Promise<T>, ms = 500): Promise<T | null> {
  return Promise.race([
    p.catch(() => null),
    new Promise<null>((r) => setTimeout(() => r(null), ms)),
  ]);
}

/** What a list brought: each frame that landed, and each named lost with its reason. */
type Landed = { got: ConformantFrame[]; named: [number, string][] };

function listen(s: ConformantSession, order: [number, number][], resend: number[] = []): Landed {
  const l: Landed = { got: [], named: [] };
  s.want(order, resend, (f) => l.got.push(f), (i, reason) => l.named.push([i, reason]));
  return l;
}

const heard = (l: Landed, index: number, ms: number) =>
  until(() => l.got.some((f) => f.frameIndex === index) || l.named.some(([i]) => i === index), ms);

/** Frame `index` once it lands, null once it is named lost or `ms` pass. */
async function landed(l: Landed, index: number, ms = 500): Promise<ConformantFrame | null> {
  await heard(l, index, ms);
  return l.got.find((f) => f.frameIndex === index) ?? null;
}

/** The reason frame `index` was named lost: "delivered" if it landed, `none` if `ms` pass first. */
async function lostWhy(l: Landed, index: number, ms = 500, none = "nothing"): Promise<string> {
  await heard(l, index, ms);
  if (l.got.some((f) => f.frameIndex === index)) return "delivered";
  return l.named.find(([i]) => i === index)?.[1] ?? none;
}

const untilDials = (rig: Rig, n: number) => until(async () => (await rig.dialsSinceOpen()) >= n, 3000);

/** Timestamps must be real values, not the zeros a missing clock hands back in a worker. */
async function workerSafe(rig: Rig, check: Check) {
  const s = await rig.open();
  const l = listen(s, [[3, 3]]);
  await settle();
  await rig.fake().pushFrame(3, enc.encode("frame-three"));
  const f = await landed(l, 3);
  check(f !== null, `${rig.name}: the listed frame arrives`);
  if (f === null) return s.close();

  check(f.frameIndex === 3, `${rig.name}: frame index round-trips`);
  check(f.timing.askMs > 0, `${rig.name}: askMs is a real clock reading, not 0`);
  check(f.timing.lastChunkMs > 0, `${rig.name}: lastChunkMs is a real clock reading, not 0`);
  check(f.timing.lastChunkMs >= f.timing.askMs, `${rig.name}: the frame arrives at or after the ask`);
  s.close();
}

/** A list replaces the last without ending the session: both go out, and the session serves the newer. */
async function aListReplacesTheLast(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  listen(s, [[0, 4]]);
  await settle();
  const after = listen(s, [[9, 9]]);
  await settle();

  const wants = (await t.controlMessages()).filter((m) => m.op === "want").length;
  check(wants === 2, `${rig.name}: each list goes out as a want (${wants})`);
  check(!(await t.didClose()), `${rig.name}: replacing a list does not close the session`);

  await t.pushFrame(9, enc.encode("after-replace"));
  check(text(await landed(after, 9)) === "after-replace", `${rig.name}: the session serves the newer list`);
  s.close();
}

/** A frame's buffer crosses a worker boundary as a move, and takes no sibling with it. */
async function transferable(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  const l = listen(s, [[1, 2]]);
  await settle();
  await t.pushOnOneStream([
    [1, enc.encode("frame-one")],
    [2, enc.encode("frame-two")],
  ]);
  const [f1, f2] = [await landed(l, 1), await landed(l, 2)];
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

/** After a closure the sessions refuse the list; the downloader re-dials and serves it. */
async function listAfterClose(rig: Rig, check: Check, s: ConformantSession, index: number, what: string) {
  if (rig.closure === "fail") {
    let refused = "";
    try {
      s.want([[index, index]], [], () => {});
    } catch (e) {
      refused = String((e as Error)?.message ?? e);
    }
    check(refused !== "", `${rig.name}: a list against a closed session is refused at once (${what})`);
    return;
  }
  const dials = await rig.dialsSinceOpen();
  const l = listen(s, [[index, index]]);
  const dialed = await untilDials(rig, dials + 1);
  check(dialed, `${rig.name}: a list after a closure dials afresh (${what})`);
  if (!dialed) return;
  await rig.fake().pushFrame(index, enc.encode("after-close"));
  check(text(await landed(l, index, 2000)) === "after-close", `${rig.name}: and is served on the new session (${what})`);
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

/** A closed session is noticed at once; a live one names nothing of its list lost. */
async function noticesClose(rig: Rig, check: Check) {
  const closedFirst = await rig.open();
  if (await serverGone(rig, check, "closed before the list")) {
    await settle();
    await listAfterClose(rig, check, closedFirst, 1, "closed before the list");
  }
  closedFirst.close();

  const closedDuring = await rig.open();
  const inFlight = listen(closedDuring, [[2, 2]]);
  await settle();
  const t1 = Date.now();
  if (await serverGone(rig, check, "closed with a list in flight")) {
    const why = await lostWhy(inFlight, 2, 5000);
    check(why !== "nothing" && why !== "delivered", `${rig.name}: a frame listed when the session closes is named lost (${why})`);
    check(Date.now() - t1 < 5000, `${rig.name}: it is named at once`);
  }
  closedDuring.close();

  // `closed` alone, with the media stream left open: the session object is the signal.
  const quietClose = await rig.open();
  if (await serverGone(rig, check, "closed with the stream left open", false)) {
    await settle();
    await listAfterClose(rig, check, quietClose, 4, "closed with the stream left open");
  }
  quietClose.close();

  const live = await rig.open();
  const pending = listen(live, [[3, 3]]);
  await new Promise((r) => setTimeout(r, 300));
  check(pending.named.length === 0, `${rig.name}: a live session names no frame of its list lost`);
  live.close();
}

/** The per-frame mode needs independent streams; one ordered stream has the shared mode alone. */
function streamModes(rig: Rig, what: string): ("shared" | "per-frame")[] {
  if (!rig.oneStream) return ["shared", "per-frame"];
  rig.oneStream(`${rig.name}: ${what}, per-frame mode`);
  return ["shared"];
}

/** A list's frames arrive either as one stream carrying many or as a stream each: every one once, in order, with its bytes and timings. */
async function bothStreamModes(rig: Rig, check: Check) {
  for (const mode of streamModes(rig, "every frame of a list lands once, in order")) {
    const s = await rig.open();
    const t = rig.fake();
    const l = listen(s, [[0, 2]]);
    await settle();
    const frames = [0, 1, 2].map((i) => [i, enc.encode(`frame-${i}`)] as [number, Uint8Array]);
    if (mode === "shared") await t.pushOnOneStream(frames);
    else for (const [i, c] of frames) await t.pushFrame(i, c);
    await until(() => l.got.length >= 3, 1000);
    await settle();
    const order = l.got.map((f) => f.frameIndex).join();
    check(order === "0,1,2", `${rig.name}: every frame of a ${mode} list lands once, in order (got ${order})`);
    check(l.got.every((f) => text(f) === `frame-${f.frameIndex}`), `${rig.name}: ${mode} frames carry their bytes`);
    check(
      l.got.every((f) => f.timing.askMs > 0 && f.timing.lastChunkMs >= f.timing.askMs),
      `${rig.name}: ${mode} frames carry real timings`,
    );
    s.close();
  }
}

/** A session opened at load serves a list made later without dialling a second time. */
async function oneDialServesLaterAsks(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  check((await rig.dialsSinceOpen()) === 1, `${rig.name}: connecting dials once`);
  await settle();
  const l = listen(s, [[7, 7]]);
  await settle();
  await t.pushFrame(7, enc.encode("late-ask"));
  check(text(await landed(l, 7)) === "late-ask", `${rig.name}: a list long after the dial is served`);
  check((await rig.dialsSinceOpen()) === 1, `${rig.name}: serving it dials no second transport`);
  s.close();
}

/**
 * A uni stream that ends mid-frame has lost that frame: it is named on the list's refusal path,
 * never delivered, and the whole frame before it still arrives.
 * docs/CLIENTS.md#a-truncated-frame-is-a-failure
 */
async function aTruncatedFrameIsAFailure(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  const { got, named } = listen(s, [[0, 1]]);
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

/** A session that dies mid-list names every frame it still owed, each once. */
async function aDeadSessionNamesWhatItOwed(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  const { got, named } = listen(s, [[0, 2]]);
  await settle();
  await t.pushFrame(0, enc.encode("frame-zero"));
  await until(() => got.length >= 1, 1000);
  if (!(await serverGone(rig, check, "mid-list"))) return s.close();
  await until(() => named.length >= 2, 1000);
  await settle();

  const owed = [...new Set(named.map(([i]) => i))].sort((a, b) => a - b).join();
  check(owed === "1,2", `${rig.name}: every frame the dead session still owed is named (${owed || "none"})`);
  check(named.length === 2, `${rig.name}: each of them once (${named.map(([i]) => i).join() || "none"})`);
  check(
    got.length === 1 && got[0]?.frameIndex === 0,
    `${rig.name}: the frame that did arrive is not among them (${got.map((f) => f.frameIndex).join() || "none"})`,
  );
  s.close();
}

/** A frame one list lost and the next names again fails with the next one's own reason. */
async function aLaterFailureIsNotTheFirstListsOne(rig: Rig, check: Check) {
  const s = await rig.open();
  const t = rig.fake();
  const first = listen(s, [[3, 3]]);
  await settle();
  await t.pushTruncatedFrame(3, enc.encode("frame-three-and-more"), 4);
  await until(() => first.named.length >= 1, 1000);
  let why: string;
  try {
    const again = listen(s, [[3, 3]], [3]);
    await settle();
    if (!(await serverGone(rig, check, "after a lost frame"))) return s.close();
    why = await lostWhy(again, 3, 2000);
  } catch (e) {
    // Where one stream is the session, the cut closed it, and the list is refused with the closure's reason.
    why = String((e as Error)?.message ?? e);
  }
  check(why !== "nothing" && !why.includes("truncated"), `${rig.name}: a frame lost, listed again, fails with its own reason (${why})`);
  s.close();
}

/** A closed session can be replaced: the next connect serves frames again. */
async function redialsAfterClosure(rig: Rig, check: Check) {
  const first = await rig.open();
  if (await serverGone(rig, check, "before a redial")) {
    await settle();
    // The downloader re-dials by itself — proven in noticesClose. Here: a fresh client after it.
    await listAfterClose(rig, check, first, 1, "redial");
  }
  first.close();

  const second = await rig.open();
  const t = rig.fake();
  const l = listen(second, [[5, 5]]);
  await settle();
  await t.pushFrame(5, enc.encode("after-redial"));
  check(text(await landed(l, 5)) === "after-redial", `${rig.name}: a session opened after a closure serves frames again`);
  second.close();
}

/** A frame slow on its own stream holds back no frame on another: delivery is independent. */
async function aSlowFrameHoldsNoOther(rig: Rig, check: Check) {
  if (rig.oneStream) return rig.oneStream(`${rig.name}: a frame slow on its own stream holds no other`);
  const s = await rig.open();
  const { got } = listen(s, [[0, 1]]);
  await settle();
  await rig.fake().trickleFrame(0, enc.encode("slow".repeat(40)), 5, 100);
  await rig.fake().pushFrame(1, enc.encode("fast"));
  await until(() => got.length >= 2, 2000);
  const order = got.map((f) => f.frameIndex).join();
  check(order === "1,0", `${rig.name}: a frame slow on its own stream holds no other (${order || "none"})`);
  s.close();
}

/** Call order is wire order, each list a `want` whose `resend` is left out when it names nothing. docs/WIRE.md §The list */
async function aListIsOnTheWireInCallOrder(rig: SessionRig, check: Check) {
  const s = await rig.open();
  s.want([[7, 7]], [], () => {});
  s.want([[3, 6]], [5], () => {});
  await settle();
  const wire = JSON.stringify(await rig.fake().controlMessages());
  const want = JSON.stringify([{ op: "want", order: [[7, 7]] }, { op: "want", order: [[3, 6]], resend: [5] }]);
  check(wire === want, `${rig.name}: two lists reach the wire as wants, in call order (${wire})`);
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

/** The TS WebTransport client marks a dial that never reached the server, and not a series refused behind `ready`:
 *  the mark alone sends the downloader to the WebSocket. */
async function onlyAnUnreachedDialIsMarked(rig: SessionRig, check: Check) {
  if (rig.name !== "transport-ts") return;
  rig.hangNextDial();
  const hung = await rig.dial(CERT, { dialMs: 100 }).then((s) => (s.close(), null), (e) => e);
  check(hung?.unreached === true, `${rig.name}: a dial that never settles is marked unreached (${hung?.unreached})`);
  rig.refuseNextDial(2, "series not found");
  const refused = await rig.open().then((s) => (s.close(), null), (e) => e);
  check(refused !== null && refused.unreached === undefined, `${rig.name}: a refusal is not (${refused?.message ?? "connected"}, ${refused?.unreached})`);
}

/** An opening list rides the dial's URL and is armed at once: served behind the accept, never sent on control. */
async function anOpeningListRidesTheUrl(rig: SessionRig, check: Check) {
  const got: ConformantFrame[] = [];
  const s = await rig.dial(CERT, { list: { from: 0, to: 2, onFrame: (f) => got.push(f), onError: () => {} } });
  const url = rig.dialUrl();
  check(url.endsWith("?ask=list:0-2"), `${rig.name}: an opening list rides the dial's URL (${url})`);
  await rig.fake().pushOnOneStream([0, 1, 2].map((i) => [i, enc.encode(`frame-${i}`)] as [number, Uint8Array]));
  await until(() => got.length >= 3, 1000);
  await settle();
  const order = got.map((f) => f.frameIndex).join();
  check(order === "0,1,2", `${rig.name}: and every frame of it reaches onFrame, once and in order (${order || "none"})`);
  const ops = (await rig.fake().controlMessages()).map((m) => m.op);
  check(!ops.includes("want"), `${rig.name}: without being sent on the control stream (${ops.join() || "nothing"})`);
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

/** `mediaReads` counts the reads of the media streams, one per chunk: what the downloader's `telemetry` reply reports. */
async function mediaReadsCountsTheMediaReads(rig: SessionRig, check: Check) {
  const s = await rig.open();
  const before = s.stats().mediaReads;
  const l = listen(s, [[0, 0]]);
  await settle();
  await rig.fake().trickleFrame(0, enc.encode("three-chunks".repeat(4)), 3, 20);
  await landed(l, 0, 1000);
  const after = s.stats().mediaReads;
  check(before === 0 && after === 3, `${rig.name}: mediaReads counts a read per media chunk (${before} before, ${after} after 3)`);
  s.close();
}

/** **An envelope a client cannot read fails its frame and stops its stream alone**: the server
 *  drops the rest of that frame, and the session serves the next list. docs/WIRE.md#fod-messages */
async function anUnreadableEnvelopeStopsItsStreamAlone(rig: SessionRig, check: Check) {
  if (rig.oneStream) return rig.oneStream(`${rig.name}: an unreadable envelope stops its own stream`);
  const s = await rig.open();
  const l = listen(s, [[3, 3]]);
  await settle();
  const cancelled = rig.pushUnreadableFrame(3);
  const said = await lostWhy(l, 3, 1000, "nothing within 1 s");
  check(said.includes("invalid frame length 2"), `${rig.name}: the unreadable frame fails with its reason (${said})`);
  check(await until(cancelled, 1000), `${rig.name}: its stream is cancelled, so the server stops writing it`);
  const next = listen(s, [[4, 4]]);
  await settle();
  await rig.fake().pushFrame(4, enc.encode("frame-four"));
  const got = await landed(next, 4, 1000);
  check(got?.frameIndex === 4, `${rig.name}: the next list is served (${got?.frameIndex ?? "none"})`);
  check(!(await rig.fake().didClose()), `${rig.name}: the session stays open`);
  s.close();
}

/** **A frame cut short is the session's loss only when the cut is the session's end**: where one stream is the session,
 *  the session reads closed when the cut frame is named, so the downloader owes it to the re-dial; where a frame has a
 *  stream of its own, the session is still live and the frame is refused. docs/CLIENTS.md#a-truncated-frame-is-a-failure */
async function aCutIsTheSessionsLossOnlyAtItsEnd(rig: SessionRig, check: Check) {
  const s = await rig.open();
  const closedAtCut: boolean[] = [];
  s.want([[1, 1]], [], () => {}, () => void closedAtCut.push(Boolean(s.stats().closed)));
  await settle();
  await rig.fake().pushTruncatedFrame(1, enc.encode("frame-one-and-then-some"), 5);
  await until(() => closedAtCut.length >= 1, 1000);
  const want = rig.oneStream ? "closed" : "live";
  const got = closedAtCut.length ? (closedAtCut[0] ? "closed" : "live") : "not named";
  check(got === want, `${rig.name}: the session reads ${want} when the cut frame is named (${got})`);
  s.close();
}

/** **A refused series is named by its code and reason**, whichever carrier refused it and
 *  whether the dial or the first list is what fails: a page tells "not found" from "busy" by them. */
async function aRefusedSeriesIsNamedByItsCode(rig: SessionRig, check: Check) {
  for (const [code, reason] of [[2, "series not found"], [5, "server busy"]] as const) {
    rig.refuseNextDial(code, reason);
    let said = "";
    try {
      const s = await rig.open();
      said = await lostWhy(listen(s, [[0, 0]]), 0, 1000);
      s.close();
    } catch (e) {
      said = String((e as Error)?.message ?? e);
    }
    check(said.includes(`(code ${code}): ${reason}`), `${rig.name}: a refusal with code ${code} is named by it (${said})`);
  }
}
/** The surface a session's own `connect` and reader offer, which the downloader's rig cannot reach. */
export async function runSessionClauses(rig: SessionRig, check: Check): Promise<void> {
  await runEach(rig, check, [
    aListIsOnTheWireInCallOrder,
    aDialThatNeverSettlesIsClosedAtItsDeadline,
    onlyAnUnreachedDialIsMarked,
    anOpeningListRidesTheUrl,
    anEmptyHashDialsUnpinned,
    mediaReadsCountsTheMediaReads,
    aRefusedSeriesIsNamedByItsCode,
    anUnreadableEnvelopeStopsItsStreamAlone,
    aCutIsTheSessionsLossOnlyAtItsEnd,
  ]);
}

export async function runClauses(rig: Rig, check: Check): Promise<void> {
  await runEach(rig, check, [
    workerSafe,
    aListReplacesTheLast,
    transferable,
    noticesClose,
    bothStreamModes,
    oneDialServesLaterAsks,
    redialsAfterClosure,
    aTruncatedFrameIsAFailure,
    aDeadSessionNamesWhatItOwed,
    aLaterFailureIsNotTheFirstListsOne,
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
