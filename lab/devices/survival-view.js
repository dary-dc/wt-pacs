/** The survival driver's half in the view worker, `lab.check`'s module: each arrival, each refusal, and both sessions' resumes. docs/phone-rows/survival-device.md */
import { now } from "../../client/view/clock.js";

let arrivals = [];
let refusals = [];
let fromCache = 0;

/** From now on every frame taken is kept as `[index, at]` and every refusal as `[index, at, lost, withheld after it]` until `read`. */
export function watch({ controller }) {
  const take = controller.take.bind(controller);
  controller.take = (f) => {
    arrivals.push([f.frameIndex, now()]);
    if (f.info.stamps?.cacheRead) fromCache += 1;
    return take(f);
  };
  const refused = controller.refused.bind(controller);
  controller.refused = (i, reason, lost = false) => {
    const result = refused(i, reason, lost);
    refusals.push([i, now(), lost, controller.store.withheld.has(i), reason]);
    return result;
  };
}

const sessionOf = (client) => client && (({ closed, inFlight, resumedAt, recycledAt }) => ({ closed, inFlight, resumedAt, recycledAt }))(client.stats());

/** What was kept since the last `read`, and the state now. */
export function read({ controller }) {
  const kept = {
    at: now(), arrivals, refusals, withheld: controller.store.withheld.size, fromCache, current: controller.current,
    view: sessionOf(controller.client), exact: sessionOf(controller.exactClient),
  };
  arrivals = [];
  refusals = [];
  return kept;
}
