/** The exact frame's stages, recorded beside the controller in the view worker under `?stages=1`. lab/exact-stages/README.md */
import { now } from "../../client/view/clock.js";

const asks = [];
const paints = [];
/** Each view frame taken, `[index, epoch ms]`: when the view's download ends around a press. */
const views = [];

/** Once the exact series' client is up: each exact ask and each paint, timed on the epoch clock the page shares. */
export async function arm({ controller }) {
  for (const end = performance.now() + 30000; !controller.exactClient; await new Promise((r) => setTimeout(r, 5))) {
    if (performance.now() > end) throw new Error("no exact series' client in 30 s");
  }
  const take = controller.take.bind(controller);
  controller.take = (f) => (views.push([f.frameIndex, now()]), take(f));
  const client = controller.exactClient;
  const request = client.requestFrame.bind(client);
  client.requestFrame = (i) => {
    const ask = { i, asked: now() };
    asks.push(ask);
    return request(i).then((r) => Object.assign(ask, { resolved: now(), info: r.info }) && r);
  };
  const paint = controller.paint;
  controller.paint = async (f, d) => {
    const start = now();
    const r = await paint(f, d);
    const ask = f && asks.find((a) => a.info === f.info);
    if (ask) paints.push({ i: ask.i, start, end: now(), ms: r?.ms });
    return r;
  };
  return "armed";
}

/** Each exact ask with the downloader's and decoder's stamps and its first paint; nothing that carries pixels. */
export function log() {
  return { asks: asked(), views };
}

function asked() {
  return asks.map(({ i, asked, resolved, info }) => ({
    i, asked, resolved, exact: info?.exact, route: info?.route, wireBytes: info?.wireBytes, stamps: info?.stamps,
    paint: paints.find((p) => p.i === i && p.start >= resolved) ?? null,
  }));
}
