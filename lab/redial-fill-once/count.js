// lab/fill-cut/count.js's reads, and each envelope head read off a media stream: the frame on the wire, by dial.
import "/lab/fill-cut/count.js";
const channel = new BroadcastChannel("fill-cut");
const at = () => performance.timeOrigin + performance.now();
const media = new WeakSet();
const Counted = globalThis.WebTransport;
globalThis.WebTransport = class extends Counted {
  get incomingUnidirectionalStreams() {
    const mark = new TransformStream({ transform(stream, out) { media.add(stream); out.enqueue(stream); } });
    return super.incomingUnidirectionalStreams.pipeThrough(mark);
  }
};
const getReader = ReadableStream.prototype.getReader;
ReadableStream.prototype.getReader = function (options) {
  const reader = getReader.call(this, options);
  if (!media.has(this)) return reader;
  const read = reader.read.bind(reader);
  // The envelope: [4 B BE envelope_len][4 B BE index][coded frame], envelope_len counting the index (docs/WIRE.md).
  const head = new Uint8Array(8);
  let inHead = 0, left = 0;
  reader.read = async (...a) => {
    const got = await read(...a);
    const bytes = got.value instanceof Uint8Array ? got.value : null;
    for (let i = 0; bytes && i < bytes.length; ) {
      if (left > 0) { const n = Math.min(left, bytes.length - i); left -= n; i += n; continue; }
      head[inHead++] = bytes[i++];
      if (inHead < 8) continue;
      const view = new DataView(head.buffer);
      left = view.getUint32(0) - 4;
      inHead = 0;
      channel.postMessage({ kind: "wire", index: view.getUint32(4), at: at() });
    }
    return got;
  };
  return reader;
};
