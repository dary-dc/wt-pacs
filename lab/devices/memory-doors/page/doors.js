// The page side of docs/app/evidence/iphone-memory-doors.md: each door the app offers, read for exact bytes, in rounds.
import { MIB, pattern, which, loop16 } from "./pattern.js";

const q = new URLSearchParams(location.search);
const runtime = q.get("runtime"), rounds = Number(q.get("rounds")), seed = Number(q.get("seed")), mutant = q.get("mutant") ?? "";
const post = (row) => webkit.messageHandlers.row.postMessage(JSON.stringify({ runtime, mutant, ...row }));
const ask = (action) => webkit.messageHandlers.ask.postMessage(action);
const swap = mutant === "page";
const now = () => performance.timeOrigin + performance.now();

function shuffled(items, s) {
  const out = [...items];
  for (let i = out.length - 1; i > 0; i--) {
    s = (s * 1103515245 + 12345) % 2147483648;
    const j = s % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

function stringOf(bytes, unitBytes) {
  const units = unitBytes === 2 ? new Uint16Array(bytes.buffer) : bytes;
  let s = "";
  for (let i = 0; i < units.length; i += 8192) s += String.fromCharCode.apply(null, units.subarray(i, i + 8192));
  return s;
}

const wasmBytes = await (await fetch("strings.wasm")).arrayBuffer();
function wasmCopier(builtin) {
  try {
    const module = builtin ? new WebAssembly.Module(wasmBytes, { builtins: ["js-string"] }) : new WebAssembly.Module(wasmBytes);
    const imports = builtin ? {} : { "wasm:js-string": { charCodeAt: (s, i) => s.charCodeAt(i) } };
    const { exports } = new WebAssembly.Instance(module, imports);
    return (s) => {
      exports.copy(s, s.length, 0);
      return new Uint8Array(exports.memory.buffer, 0, 2 * s.length);
    };
  } catch (e) {
    return `${e.name}: ${e.message}`;
  }
}

const encoder = new TextEncoder();
const converters = {
  loop16: (s) => loop16(s, swap),
  encodeInto: (s) => {
    const out = new Uint8Array(3 * s.length);
    return out.subarray(0, encoder.encodeInto(s, out).written);
  },
  wasmBuiltin: wasmCopier(true),
  wasmImport: wasmCopier(false),
  latin1: (s) => {
    const out = new Uint8Array(s.length);
    for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
    return out;
  },
};
const sixteen = ["loop16", "encodeInto", "wasmBuiltin", "wasmImport"];
const buffers = globalThis.webkit?.buffers;
const a = pattern(MIB, 0);
const sources = {
  page16: () => stringOf(a, 2),
  page8: () => stringOf(a, 1),
  buffer16: buffers?.heap && (() => buffers.heap.asUTF16String()),
  buffer8: buffers?.heap && (() => buffers.heap.asLatin1String()),
  bufferLive16: buffers?.live && (() => buffers.live.asUTF16String()),
};
post({ door: "page", buffers: typeof buffers, names: ["live", "liveOff", "heap"].filter((n) => buffers?.[n]),
  converters: Object.fromEntries(Object.entries(converters).map(([k, v]) => [k, typeof v === "function" ? "ok" : v])) });

const arms = [{ source: "copy" }, { source: "scheme" }];
for (const [source, get] of Object.entries(sources)) {
  if (!get) continue;
  for (const converter of source.endsWith("8") ? ["latin1"] : sixteen)
    if (typeof converters[converter] === "function") arms.push({ source, converter });
}

/** One arm over REPS MiB, since the page's clock steps by a millisecond: the times are for REPS MiB, the check the last. */
const REPS = 16;
async function runArm({ source, converter }) {
  if (source === "copy") return copyArm();
  if (source === "scheme") return schemeArm();
  let getMs = 0, convertMs = 0, out;
  for (let k = 0; k < REPS; k++) {
    const t0 = performance.now();
    const s = sources[source]();
    const t1 = performance.now();
    out = converters[converter](s);
    const t2 = performance.now();
    getMs += t1 - t0;
    convertMs += t2 - t1;
  }
  return { mib: REPS, getMs, convertMs, which: which(out, MIB) };
}

function copyArm() {
  let out;
  const t0 = performance.now();
  for (let k = 0; k < REPS; k++) out = new Uint8Array(a);
  return { mib: REPS, getMs: 0, convertMs: performance.now() - t0, which: which(out, MIB) };
}

/** The app's scheme handler, the way bytes reach the page today: each MiB fetched whole into an ArrayBuffer. */
async function schemeArm() {
  let out;
  const t0 = performance.now();
  for (let k = 0; k < REPS; k++) out = new Uint8Array(await (await fetch("frame.bin")).arrayBuffer());
  return { mib: REPS, getMs: 0, convertMs: performance.now() - t0, which: which(out, MIB) };
}

for (const arm of arms) await runArm(arm);
for (let round = 1; round <= rounds; round++)
  for (const arm of shuffled(arms, seed + round)) post({ door: "string", round, ...arm, ...(await runArm(arm)) });

const worker = new Worker("doors-worker.js", { type: "module" });
const fromWorker = (message) => new Promise((resolve) => {
  worker.onmessage = (e) => resolve(e.data);
  worker.postMessage(message);
});
post({ door: "worker", ...(await fromWorker({ cmd: "probe" })) });
post({ door: "string-to-worker", ...(await fromWorker({ cmd: "convert", s: sources.page16() })) });

if (buffers?.live) {
  const held = { live: buffers.live.asUTF16String(), liveOff: buffers.liveOff.asUTF16String() };
  const offset = { live: 0, liveOff: 16 };
  const before = Object.fromEntries(Object.entries(held).map(([n, s]) => [n, which(loop16(s), 2 * s.length, offset[n])]));
  await ask("write-live");
  for (const n of Object.keys(held)) {
    const fresh = buffers[n].asUTF16String();
    post({ door: "named-buffer", buffer: n, units: held[n].length, before: before[n],
      heldAfter: which(loop16(held[n]), 2 * held[n].length, offset[n]), freshAfter: which(loop16(fresh), 2 * fresh.length, offset[n]) });
  }
}

async function readAll(file) {
  try {
    return which(new Uint8Array(await file.arrayBuffer()), MIB);
  } catch (e) {
    return `${e.name}`;
  }
}

/** Holds the page's main thread `ms` long and says when the worker's answer to `message` was made against its end. */
async function underHeldMain(message, ms = 500) {
  const answer = fromWorker(message);
  const end = now() + ms;
  while (now() < end);
  const got = await answer;
  return { ...got, doneBeforeHoldEndMs: Math.round(end - got.doneAt), doneAt: undefined };
}

const pick = document.getElementById("pick");
const picked = new Promise((resolve) => {
  pick.onchange = () => resolve(pick.files[0]);
  setTimeout(() => resolve(null), 15000);
});
await ask("open-panel");
const file = await picked;
post({ door: "file", step: "panel", got: file ? { name: file.name, size: file.size, type: file.type } : "timeout" });
if (file) {
  const t0 = performance.now();
  post({ door: "file", step: "main-read", which: await readAll(file), ms: performance.now() - t0 });
  post({ door: "file", step: "worker-read", ...(await fromWorker({ cmd: "read-file", file })) });
}

/** Two peers in this page, each channel's end handed to our worker; the page keeps only the signalling. */
async function dataChannelDoor() {
  if (typeof RTCPeerConnection !== "function") return post({ door: "rtc", step: "offered", got: typeof RTCPeerConnection });
  const one = new RTCPeerConnection(), two = new RTCPeerConnection();
  for (const [from, to] of [[one, two], [two, one]]) from.onicecandidate = (e) => e.candidate && to.addIceCandidate(e.candidate);
  const send = one.createDataChannel("frames", { negotiated: true, id: 0 });
  const receive = two.createDataChannel("frames", { negotiated: true, id: 0 });
  try {
    worker.postMessage({ cmd: "rtc-take", send, receive }, [send, receive]);
  } catch (e) {
    return post({ door: "rtc", step: "transfer", got: `${e.name}: ${e.message}` });
  }
  await one.setLocalDescription();
  await two.setRemoteDescription(one.localDescription);
  await two.setLocalDescription();
  await one.setRemoteDescription(two.localDescription);
  const ready = await fromWorker({ cmd: "rtc-ready" });
  post({ door: "rtc", step: "ready", ...ready, ice: one.iceConnectionState });
  return ready.send === true && ready.receive === true;
}

const commands = ["ping", "fetch", ...(file ? ["read-file"] : []), ...((await dataChannelDoor()) ? ["rtc-send"] : [])];
for (let round = 1; round <= rounds; round++)
  for (const cmd of shuffled(commands, seed + round))
    post({ door: "off-main", round, cmd, ...(await underHeldMain({ cmd, file, swap })) });

if (file) {
  await ask("rewrite-file");
  post({ door: "file", step: "after-rewrite", which: await readAll(file),
    worker: (await fromWorker({ cmd: "read-file", file })).which });
  await ask("grow-file");
  post({ door: "file", step: "after-grow", which: await readAll(file) });
}

post({ door: "done" });
await ask("done");
