/** One visit through the release's downloader over one arm's carrier, then every frame checked. lab/htj2k-transports/README.md */
import { DownloaderClient } from "/client/transport/consumer.js";

const FILL = [...Array(16).keys()];
const JUMP_AT = 4;
const JUMP_TO = 40;
const OPENJPH = "/client/decode/wasm/built/openjph";

const at = () => performance.timeOrigin + performance.now();
const protocols = [];
new BroadcastChannel("htj2k-transports").onmessage = (e) => protocols.push(e.data.protocol);
const coded = new Map();
let client = null;

/** Frames are delivered coded (`decode: false`), so a stamp is the last byte's and the jump goes as frame 4's lands. Epoch ms. */
globalThis.visit = async ({ transport, url, hash, kind, limitMs }) => {
  const lastByte = {};
  const failures = [];
  const owed = kind === "jump" ? [...FILL, JUMP_TO] : FILL;
  let finish;
  const finished = new Promise((r) => (finish = r));
  const settle = () => owed.every((i) => i in lastByte || failures.some((f) => f.i === i)) && finish(false);
  const land = (f) => {
    lastByte[f.frameIndex] = f.info.stamps.lastByte;
    coded.set(f.frameIndex, f.bytes);
    if (kind === "jump" && f.frameIndex === JUMP_AT && askAt === null) ask();
    settle();
  };
  const failed = (i, reason) => (failures.push({ i, reason }), settle());
  let askAt = null;
  const ask = () => {
    askAt = at();
    ready.then((c) => c.requestFrame(JUMP_TO)).then(land, (e) => failed(JUMP_TO, String(e?.message ?? e)));
  };
  const timer = setTimeout(() => finish(true), limitMs);
  const dial = at();
  const ready = DownloaderClient.connect(url, hash, {
    port: new Worker("/client/transport/downloader.js", { type: "module" }),
    transport,
    decode: false,
    want: FILL,
    onFrame: land,
    onError: (e) => failed(e.frameIndex, e.reason),
  });
  let error = null;
  ready.then((c) => (client = c), (e) => ((error = String(e?.message ?? e)), finish(false)));
  const timedOut = await finished;
  clearTimeout(timer);
  return { dial, askAt, end: at(), timedOut, lastByte, failures, error };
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
