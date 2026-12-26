// Our worker's side of doors.js: what it can reach, and when its reads finish, stamped as it answers.
import { MIB, pattern, which, loop16 } from "./pattern.js";

const now = () => performance.timeOrigin + performance.now();
const within = (promise, ms) => Promise.race([promise, new Promise((resolve) => setTimeout(() => resolve("timeout"), ms))]);
let rtc;

function opened(channel) {
  return channel.readyState === "open" ? true : within(new Promise((resolve) => (channel.onopen = () => resolve(true))), 10000);
}

async function sendOverChannel(spoil) {
  const sent = pattern(MIB, 0), got = new Uint8Array(MIB);
  if (spoil) sent[1000] ^= 0xff;
  let at = 0;
  rtc.receive.binaryType = "arraybuffer";
  const all = new Promise((resolve) => {
    rtc.receive.onmessage = (e) => {
      got.set(new Uint8Array(e.data), at);
      at += e.data.byteLength;
      if (at === MIB) resolve();
    };
  });
  for (let i = 0; i < MIB; i += 65536) rtc.send.send(sent.subarray(i, i + 65536));
  await within(all, 10000);
  return { which: at === MIB ? which(got, MIB) : `got ${at}` };
}

async function answer({ cmd, s, file, swap }) {
  if (cmd === "probe")
    return { webkit: typeof self.webkit, buffers: typeof self.webkit?.buffers, fileReaderSync: typeof FileReaderSync };
  if (cmd === "convert") return { units: s.length, which: which(loop16(s), MIB) };
  if (cmd === "ping") return {};
  if (cmd === "read-file") {
    const sync = which(new Uint8Array(new FileReaderSync().readAsArrayBuffer(file)), MIB);
    return { which: sync, asyncWhich: which(new Uint8Array(await file.arrayBuffer()), MIB) };
  }
  if (cmd === "rtc-ready") return { send: await opened(rtc.send), receive: await opened(rtc.receive) };
  if (cmd === "rtc-send") return sendOverChannel(swap);
  if (cmd === "fetch") return { which: which(new Uint8Array(await (await fetch("frame.bin")).arrayBuffer()), MIB) };
}

onmessage = async (e) => {
  if (e.data.cmd === "rtc-take") return void (rtc = e.data);
  let got;
  try {
    got = await answer(e.data);
  } catch (error) {
    got = { error: `${error.name}: ${error.message}` };
  }
  postMessage({ ...got, doneAt: now() });
};
