// The receiving worker: answers each message at once, on the way it came.
let back = globalThis;
const take = ({ data: m }) => {
  if (m.kind === "join") {
    if (m.port) (back = m.port).onmessage = take;
    return;
  }
  back.postMessage({ kind: "reply", i: m.i, bytes: m.bytes?.byteLength ?? 0 });
};
onmessage = take;
