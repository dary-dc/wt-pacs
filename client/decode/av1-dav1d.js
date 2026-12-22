/**
 * One AV1 stream's unit through dav1d-WASM, as a picture av1-frame.js merges: a keyframe decodes alone,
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
  const bits = M._av1_bits();
  const shift = bits > 8 ? 1 : 0;
  const heap = shift ? M.HEAPU16 : M.HEAPU8;
  const all = [0, 1, 2].map((p) => ({ heap, offset: M._av1_plane(p) >> shift, stride: Number(M._av1_stride(p)) >> shift }));
  const [width, height] = [M._av1_width(), M._av1_height()];
  // Grey is 4:0:0; colour is lossless only as 4:4:4 identity (matrix 0).
  const grey = layout === 0;
  if (!grey && !(layout === 3 && M._av1_matrix() === 0)) {
    throw new Error(`undecodable: layout ${layout}, matrix ${M._av1_matrix()} is neither grey nor 4:4:4 identity`);
  }
  return { width, height, bits, planes: grey ? all.slice(0, 1) : all };
}

