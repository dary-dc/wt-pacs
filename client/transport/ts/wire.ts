/** FoD control messages, LE u32 length + JSON: docs/WIRE.md §FoD messages; also decoded by `client/telemetry/parse.ts`. */

export type FodMsg =
  | { op: "request_frame"; frame: number }
  | { op: "stream_frames"; from: number; to: number }
  | { op: "end_stream" }
  | { op: "want"; order: [number, number][] }
  | { op: "list" }
  | { op: "frame_error"; frame_index: number; reason?: string };

const utf8Encoder = new TextEncoder();
const utf8Decoder = new TextDecoder();

export function encodeFodMsg(msg: FodMsg): Uint8Array {
  const body = utf8Encoder.encode(JSON.stringify(msg));
  const out = new Uint8Array(4 + body.length);
  new DataView(out.buffer).setUint32(0, body.length, true);
  out.set(body, 4);
  return out;
}

/** The JSON body alone, its length prefix already consumed. */
export function decodeFodBody(body: Uint8Array): FodMsg {
  return JSON.parse(utf8Decoder.decode(body)) as FodMsg;
}

/** The fill as the address's opening ask, the form `fod::ask_in_address` reads: docs/WIRE.md §The opening ask. */
export function openingAskUrl(url: string, fill: { from: number; to: number }): string {
  return `${url}${url.includes("?") ? "&" : "?"}ask=fill:${fill.from}-${fill.to}`;
}

/** `list=1` (this visit's) or `list=default` (as the deployment says) on the address: the page reads the server's `list`, said first on control. docs/WIRE.md §The list */
export function listOfferUrl(url: string, offer: ListOffer): string {
  return `${url}${url.includes("?") ? "&" : "?"}list=${offer}`;
}

export type ListOffer = "1" | "default";

/** Max `envelope_len`; the definition is docs/WIRE.md §The envelope. */
export const MAX_FRAME_LEN = 64 * 1024 * 1024;

export function hexToBytes(hex: string): Uint8Array<ArrayBuffer> {
  if (hex.length % 2 !== 0) throw new Error("hex length must be even");
  const out = new Uint8Array(hex.length / 2);
  for (let i = 0; i < out.length; i++) {
    out[i] = parseInt(hex.slice(i * 2, i * 2 + 2), 16);
  }
  return out;
}
