/** A decoded frame's memory: an `ArrayBuffer` the decoder transfers, or under the lab's `pixels: "shared"` a `SharedArrayBuffer`. docs/client/evidence/navigation-memory.md §7 */
let shared = false;

export const shareFrames = (on) => void (shared = on);

export const frameBuffer = (bytes) => (shared ? new SharedArrayBuffer(bytes) : new ArrayBuffer(bytes));

/** The transfer list a frame's message carries: a shared buffer is never listed. */
export const transferOf = (buffer) => (buffer instanceof ArrayBuffer ? [buffer] : []);
