/** One visit through the release's downloader over one arm's carrier, then every frame checked. lab/htj2k-transports/README.md */
import { DownloaderClient } from "/client/transport/consumer.js";

const FILL = [...Array(16).keys()];
const JUMP_AT = 4;
const JUMP_TO = 40;
const SCROLL_MS = 1000;
const OPENJPH = "/client/decode/wasm/built/openjph";
/** The frames a visit of each kind waits for. `move`: the want moves to frame 40; `back`: then back to 5–15; `scroll`: the want [k..15], k one up a second. */
const OWED = { plain: FILL, jump: [...FILL, JUMP_TO], move: [...FILL.slice(0, JUMP_AT + 1), JUMP_TO], back: [...FILL, JUMP_TO], scroll: [FILL.at(-1)] };

const at = () => performance.timeOrigin + performance.now();
const protocols = [];
/** ws-dials.js's dials and closes, epoch ms. */
const wire = [];
new BroadcastChannel("htj2k-transports").onmessage = (e) => (e.data.protocol ? protocols.push(e.data.protocol) : wire.push(e.data));
const coded = new Map();
let client = null;

/** Frames are delivered coded (`decode: false`), so a stamp is the last byte's and the jump goes as frame 4's lands. Epoch ms. */
globalThis.visit = async ({ transport, downloader = "/client/transport/downloader.js", url, hash, kind, limitMs }) => {
  const lastByte = {};
  const failures = [];
  const owed = OWED[kind];
  let finish;
  const finished = new Promise((r) => (finish = r));
  const settle = () => owed.every((i) => i in lastByte || failures.some((f) => f.i === i)) && finish(false);
  const land = (f) => {
    lastByte[f.frameIndex] ??= f.info.stamps.lastByte;
    coded.set(f.frameIndex, f.bytes);
    if (f.frameIndex === JUMP_AT && askAt === null && kind !== "plain" && kind !== "scroll") ask();
    if (f.frameIndex === JUMP_TO && kind === "back" && backAt === null) {
      backAt = at();
      ready.then((c) => c.want(FILL.slice(JUMP_AT + 1)));
    }
    settle();
  };
  const failed = (i, reason) => (failures.push({ i, reason }), settle());
  let askAt = null;
  let backAt = null;
  const ask = () => {
    askAt = at();
    if (kind === "jump") ready.then((c) => c.requestFrame(JUMP_TO)).then(land, (e) => failed(JUMP_TO, String(e?.message ?? e)));
    else ready.then((c) => c.want([JUMP_TO]));
  };
  const timer = setTimeout(() => finish(true), limitMs);
  const dial = at();
  const ready = DownloaderClient.connect(url, hash, {
    port: new Worker(downloader, { type: "module" }),
    transport,
    decode: false,
    want: FILL,
    onFrame: land,
    onError: (e) => failed(e.frameIndex, e.reason),
  });
  let scroll = null;
  if (kind === "scroll") {
    let k = 0;
    scroll = setInterval(() => ++k < FILL.length && ready.then((c) => c.want(FILL.slice(k))), SCROLL_MS);
  }
  let error = null;
  ready.then((c) => (client = c), (e) => ((error = String(e?.message ?? e)), finish(false)));
  const timedOut = await finished;
  clearTimeout(timer);
  clearInterval(scroll);
  return { dial, askAt, backAt, end: at(), timedOut, lastByte, failures, error, wire };
};

/** Each frame decoded by the product's decoder and its samples' XXH3-64 checked: index → true, false or a reason; and each GET's protocol, by now reported. */
globalThis.check = async (digests) => {
  const worker = new Worker("/client/decode/decoder.js", { type: "module" });
  const answers = [];
  worker.onmessage = (e) => answers.shift()?.(e.data);
  const next = () => new Promise((r) => answers.push(r));
  const { port1, port2 } = new MessageChannel();
  port2.onmessage = () => {};
  worker.postMessage({ kind: "init", toConsumer: port1, digests,
    decoder: { glue: `${OPENJPH}/openjph.js`, wasm: `${OPENJPH}/openjph.wasm`, dir: OPENJPH } }, [port1]);
  const up = await next();
  if (up.kind !== "ready") return { error: up.reason, protocols };
  const exact = {};
  for (const [index, bytes] of [...coded].sort((a, b) => a[0] - b[0])) {
    worker.postMessage({ kind: "decode", index, key: true, bytes, stamps: {} }, [bytes.buffer]);
    const m = await next();
    exact[index] = m.kind === "done" ? m.exact : m.reason;
  }
  worker.terminate();
  client?.close();
  return { exact, protocols };
};
globalThis.__ready = true;
