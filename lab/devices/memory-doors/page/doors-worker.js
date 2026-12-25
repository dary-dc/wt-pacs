// Our worker's side of doors.js: what it can reach, and when its reads finish, stamped as it answers.
import { MIB, which, loop16 } from "./pattern.js";

const now = () => performance.timeOrigin + performance.now();

async function answer({ cmd, s, file }) {
  if (cmd === "probe")
    return { webkit: typeof self.webkit, buffers: typeof self.webkit?.buffers, fileReaderSync: typeof FileReaderSync };
  if (cmd === "convert") return { units: s.length, which: which(loop16(s), MIB) };
  if (cmd === "ping") return {};
  if (cmd === "read-file") {
    const sync = which(new Uint8Array(new FileReaderSync().readAsArrayBuffer(file)), MIB);
    return { which: sync, asyncWhich: which(new Uint8Array(await file.arrayBuffer()), MIB) };
  }
  if (cmd === "fetch") return { which: which(new Uint8Array(await (await fetch("frame.bin")).arrayBuffer()), MIB) };
}

onmessage = async (e) => {
  let got;
  try {
    got = await answer(e.data);
  } catch (error) {
    got = { error: `${error.name}: ${error.message}` };
  }
  postMessage({ ...got, doneAt: now() });
};
