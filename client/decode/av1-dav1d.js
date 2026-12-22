/**
 * One AV1 stream's unit through dav1d-WASM, as a picture av1-frame.js places: a keyframe decodes alone,
 * any other unit only after its predecessor, here. Build: client/decode/wasm/dav1d; seam: docs/av1/adr-unit.md §2–3.
 */
import { continues } from "./av1-payload.js";
import { instantiate } from "./wasm-glue.js";

let M = null;
let ptr = 0;
let cap = 0;
/** The unit this decoder decoded last, `{ index }`: what a unit of a group decodes against. */
let last = null;

export async function init(d) {
  M = await instantiate(d, "Dav1dModule", { mainScriptUrlOrBlob: d.glue });
  const opened = M._av1_open(d.threads ?? 1);
  if (opened < 0) throw new Error(`dav1d_open: ${opened}`);
}

/** A view of the unit's picture, valid until the next decode. */
export function picture(bytes, unit = { key: true }) {
  continues(last, unit);
  last = null;
  if (bytes.length > cap) {
    if (ptr) M._free(ptr);
    cap = bytes.length;
    ptr = M._malloc(cap);
  }
  M.HEAPU8.set(bytes, ptr);
  // A unit of a group sent as a keyframe then fails, not decodes against the previous unit's references.
  if (unit.key) M._av1_flush();
  const r = M._av1_decode(ptr, bytes.length);
  if (r < 0) throw new Error(`undecodable: dav1d ${r}`);
  // dav1d returns a scalable unit's lowest spatial layer first: refused, never shown as the frame.
  const top = M._av1_top_layer();
  if (top) throw new Error(`undecodable: a unit with ${top + 1} spatial layers`);
  const p = held();
  if (unit.index !== undefined) last = { index: unit.index };
  return p;
}

function held() {
  const layout = M._av1_layout();
  if (layout === 3) throw new Error("undecodable: three planes: lossless AV1 colour, decoded in the lab only");
  if (layout !== 0) throw new Error(`undecodable: layout ${layout}, not grey 4:0:0`);
  const bits = M._av1_bits();
  const shift = bits > 8 ? 1 : 0;
  const plane = { heap: shift ? M.HEAPU16 : M.HEAPU8, offset: M._av1_plane(0) >> shift, stride: Number(M._av1_stride(0)) >> shift };
  return { width: M._av1_width(), height: M._av1_height(), bits, planes: [plane] };
}
