/** A decoded frame's memory: a transferred `ArrayBuffer`, a `SharedArrayBuffer` (`pixels: "shared"`), or a lent slot (`pixels: "slots"`). docs/client/evidence/frame-slots.md */
let shared = false;

export const shareFrames = (on) => void (shared = on);

/** A frame's bytes: the start of its decoder's `slot` where it fits, else a buffer of its own. */
export function frameBuffer(bytes, slot) {
  if (slot && bytes <= slot.length) return slot.subarray(0, bytes);
  return new Uint8Array(shared ? new SharedArrayBuffer(bytes) : new ArrayBuffer(bytes));
}

/** The transfer list a frame's message carries: a shared buffer is never listed. */
export const transferOf = (buffer) => (buffer instanceof ArrayBuffer ? [buffer] : []);

/** `takes[s]` counts slot s's takes, odd while held; a slot is a multiple of 8 bytes, so its offset suits every sample type. */
export function carve(count, frameBytes) {
  const slotBytes = Math.ceil(frameBytes / 8) * 8;
  return { buffer: new SharedArrayBuffer(count * slotBytes), takes: new Int32Array(new SharedArrayBuffer(4 * count)), slotBytes };
}

/** Any thread may claim; null when every slot is held. */
export function claim({ buffer, takes, slotBytes }) {
  for (let slot = 0; slot < takes.length; slot++) {
    const t = Atomics.load(takes, slot);
    if (t % 2 === 0 && Atomics.compareExchange(takes, slot, t, t + 1) === t) {
      return { slot, take: t + 1, bytes: new Uint8Array(buffer, slot * slotBytes, slotBytes) };
    }
  }
  return null;
}

export const held = ({ takes }, slot, take) => Atomics.load(takes, slot) === take;

/** The view worker's side, the only thread that frees: a `dry` decoder hears `freed` at the next free, so none blocks or misses it. */
export class SlotLender {
  #waiting = new Set();

  constructor(slots, shed) {
    this.slots = slots;
    this.shed = shed;
  }

  /** A double free throws: it would show one frame's pixels under another's index. */
  free(slot, take) {
    if (Atomics.compareExchange(this.slots.takes, slot, take, take + 1) !== take) {
      throw new Error(`slot ${slot} freed under take ${take}, but its count is ${Atomics.load(this.slots.takes, slot)}`);
    }
    for (const port of this.#waiting) port.postMessage({ kind: "freed" });
    this.#waiting.clear();
  }

  heard({ kind, slot, take }, port) {
    if (kind === "free") return this.free(slot, take);
    if (kind !== "dry") return;
    if (this.slots.takes.some((t) => t % 2 === 0)) return void port.postMessage({ kind: "freed" });
    this.#waiting.add(port);
    this.shed();
  }
}
