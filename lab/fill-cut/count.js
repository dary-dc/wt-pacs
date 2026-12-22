// Each read of a media stream, posted with its session's dial and the shared clock in unix ms; nothing the downloader does changes.
const channel = new BroadcastChannel("fill-cut");
const at = () => performance.timeOrigin + performance.now();
const dialOf = new WeakMap();
let dials = 0;

const NativeTransport = globalThis.WebTransport;
globalThis.WebTransport = class extends NativeTransport {
  #dial;
  constructor(url, options) {
    const dial = ++dials;
    channel.postMessage({ kind: "dial", dial, at: at() });
    super(url, options);
    this.#dial = dial;
    this.ready.then(() => channel.postMessage({ kind: "dial-ready", dial, at: at() }), () => {});
  }

  get incomingUnidirectionalStreams() {
    const dial = this.#dial;
    const mark = new TransformStream({ transform(stream, out) { dialOf.set(stream, dial); out.enqueue(stream); } });
    return super.incomingUnidirectionalStreams.pipeThrough(mark);
  }
};

const getReader = ReadableStream.prototype.getReader;
ReadableStream.prototype.getReader = function (options) {
  const reader = getReader.call(this, options);
  const dial = dialOf.get(this);
  if (dial === undefined) return reader;
  const read = reader.read.bind(reader);
  reader.read = async (...a) => {
    const got = await read(...a);
    if (got.value?.byteLength) channel.postMessage({ kind: "read", dial, at: at(), bytes: got.value.byteLength });
    return got;
  };
  return reader;
};
