// In the view worker, before its own modules: each frame's stamps as it lands, each ack and want as it leaves, each
// cine tick fired with when it was due, on the worker's clock (epoch ms). Read by run.mjs; the product's code is not
// touched. docs/client/evidence/play-outruns-decode.md
import { Cine } from "/client/view/clock.js";

const now = () => performance.timeOrigin + performance.now();
const log = (globalThis.__tap = []);
const handler = Object.getOwnPropertyDescriptor(MessagePort.prototype, "onmessage");
Object.defineProperty(MessagePort.prototype, "onmessage", {
  configurable: true,
  get() { return handler.get.call(this); },
  set(h) {
    handler.set.call(this, h && function (e) {
      const d = e.data;
      if (d?.stamps && d.index !== undefined) {
        const { boot, ...stamps } = d.stamps;
        log.push({ t: now(), k: "in", i: d.index, stamps, cached: d.cached });
      }
      return h.call(this, e);
    });
  },
});
const post = MessagePort.prototype.postMessage;
MessagePort.prototype.postMessage = function (m, ...rest) {
  if (m?.kind === "ack") log.push({ t: now(), k: "ack", i: m.index });
  else if (m?.kind === "want") log.push({ t: now(), k: "want", m: JSON.parse(JSON.stringify(m)) });
  return post.call(this, m, ...rest);
};
const tick = Cine.prototype.tick;
Cine.prototype.tick = function (t, vsync) {
  if (!this.stopped) log.push({ t, k: "tick", due: this.due });
  return tick.call(this, t, vsync);
};
