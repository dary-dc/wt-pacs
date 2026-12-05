// LOSSLESS-BACK-REVIEW: the product's session, each dial (its deadline and outcome) and each ask or fill reported on a channel.
import { TransportSession as Real } from "./session.js";
const bc = new BroadcastChannel("probe");
export const TransportSession = {
  async connect(url, hash, opts) {
    const t = performance.now();
    try {
      const s = await Real.connect(url, hash, opts);
      bc.postMessage(`dial ${opts?.dialMs} open ${Math.round(performance.now() - t)}`);
      const ask = s.requestFrame.bind(s), fill = s.fillFrames.bind(s);
      s.requestFrame = (i, ...a) => { bc.postMessage(`ask ${i}`); return ask(i, ...a); };
      s.fillFrames = (f, to, ...a) => { bc.postMessage(`fill ${f}-${to}`); return fill(f, to, ...a); };
      return s;
    } catch (e) {
      bc.postMessage(`dial ${opts?.dialMs} ${e?.name} ${Math.round(performance.now() - t)}`);
      throw e;
    }
  },
};
