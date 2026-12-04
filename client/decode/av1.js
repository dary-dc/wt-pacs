/**
 * An AV1 payload behind decoder.js's contract: parsed, then decoded through WebCodecs first, through dav1d-WASM
 * once WebCodecs refuses it or fails; a payload over 10 bits goes to dav1d alone.
 * docs/av1/payload-format.md §Decoder choice, per payload
 */
import { layouts, parsePayload, units } from "./av1-payload.js";
import { begin, end, merge, packNatively } from "./av1-frame.js";

let cfg = null;
let importer = (path) => import(path);
const loaded = {};

/** `d`: dav1d's `glue`, `wasm` and `dir`, `groupLength`; the demo check's `refuseWebCodecs`: docs/decode/README.md §JS passes protocol; the lab's `copyBuffer` and `pack`: docs/client/evidence/copying-a-frame-out-of-the-decoder.md. */
export async function init(d, load) {
  cfg = d;
  packNatively(d.pack === "native");
  if (load) importer = load;
  // Fetched while the session dials, compiled only on first use: docs/av1/payload-format.md §Decoder choice, per payload
  importer("./av1-dav1d.js").catch(() => {});
  if (typeof VideoDecoder === "function") importer("./av1-webcodecs.js").catch(() => {});
  for (const url of [d.glue, d.wasm]) if (url) fetch(url).then((r) => r.arrayBuffer()).catch(() => {});
}

/** Imported and initialised on first use; a failed import is not remembered, so the next payload tries again. */
function module(path) {
  return (loaded[path] ??= importer(path).then(async (m) => {
    await m.init(cfg);
    return m;
  }).catch((e) => {
    delete loaded[path];
    throw e;
  }));
}

/** `{ wc }`, the WebCodecs module once every layout's probe passed, or `{ refusal }`, why not. */
async function webcodecs(streams) {
  if (cfg.refuseWebCodecs) return { refusal: "refused by the lab's refuseWebCodecs" };
  if (typeof VideoDecoder !== "function") return { refusal: "no VideoDecoder" };
  const wc = await module("./av1-webcodecs.js").catch(() => null);
  if (!wc) return { refusal: "av1-webcodecs.js did not load" };
  for (const layout of streams) if (!(await wc.probe(layout))) return { refusal: `its ${layout} probe failed` };
  return { wc };
}

/** The last keyframe's layouts: a frame of its group has no sequence header and decodes where its keyframe did. */
let group = null;

function route(payload, top, unit, avoid) {
  if (unit.key || !group) group = layouts(payload, top);
  if (avoid === "av1-webcodecs") return {};
  return payload.depth > 10 ? { refusal: `${payload.depth} bits, over WebCodecs' 10` } : webcodecs(group);
}

export async function decodeFrame(bytes, unit = { key: true }, avoid, out) {
  if (avoid && !unit.key) throw new Error("a frame inside a group decodes on its group's decoder alone");
  const payload = parsePayload(bytes);
  const [top, low] = units(payload.frames[0], payload.split);
  let { wc, refusal } = await route(payload, top, unit, avoid);
  if (wc) {
    try {
      const [t, l] = await Promise.all([wc.picture(top, unit, "top", low ? undefined : out), low && wc.picture(low, { key: true }, "low")]);
      try {
        return { ...(l ? merge(t, l, payload) : end(begin(t, payload), l)), route: "av1-webcodecs" };
      } finally {
        t.release?.();
        l?.release?.();
      }
    } catch (e) {
      if (avoid === "av1-dav1d") throw e;
      refusal = e?.message ?? String(e);
    }
  }
  if (avoid === "av1-dav1d") throw new Error(`no WebCodecs decoder for this payload${refusal ? `: ${refusal}` : ""}`);
  const dav1d = await module("./av1-dav1d.js");
  const f = begin(dav1d.picture(top, unit), payload);
  return { ...end(f, low && dav1d.picture(low, { key: true })), route: "av1-dav1d", refusal };
}
