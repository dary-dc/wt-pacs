/**
 * Lab only, imported first by each worker beats.sh names: a beat every 100 ms, and each WebGL or postMessage call of
 * 20 ms or more, and each gap of as much from the last such call to the worker's next task, on a BroadcastChannel the
 * page stamps; each beat carries the worker's draws so far. docs/client/evidence/where-safari-holds-the-asks.md §8
 */
const SLOW_MS = 20;
const who = `${location.pathname.split("/").pop()}:${Math.random().toString(36).slice(2, 6)}`;
const channel = new BroadcastChannel("lab-beat");
const post = (m) => channel.postMessage({ who, at: Date.now(), ...m });
let draws = 0;
setInterval(() => post({ draws }), 100);

let last = null;
let pending = false;
function afterTask() {
  pending = false;
  const ms = Date.now() - last.at;
  if (ms >= SLOW_MS) post({ call: `after ${last.name}`, from: last.at, ms });
}

function timed(name, fn) {
  return function (...args) {
    const from = Date.now();
    if (name === "gl.drawArrays") draws++;
    try {
      return fn.apply(this, args);
    } finally {
      const to = Date.now();
      if (to - from >= SLOW_MS) post({ call: name, from, ms: to - from });
      last = { name, at: to };
      if (!pending) (pending = true), setTimeout(afterTask);
    }
  };
}

function wrap(proto, label) {
  for (const k of Object.getOwnPropertyNames(proto)) {
    const d = Object.getOwnPropertyDescriptor(proto, k);
    if (typeof d.value === "function" && k !== "constructor") proto[k] = timed(`${label}.${k}`, d.value);
    else if (d.set) Object.defineProperty(proto, k, { ...d, set: timed(`${label}.${k}=`, d.set) });
  }
}

if (self.WebGL2RenderingContext) wrap(WebGL2RenderingContext.prototype, "gl");
if (self.OffscreenCanvas) wrap(OffscreenCanvas.prototype, "canvas");
const own = self.postMessage;
self.postMessage = timed("postMessage", own.bind(self));
MessagePort.prototype.postMessage = timed("port.postMessage", MessagePort.prototype.postMessage);
