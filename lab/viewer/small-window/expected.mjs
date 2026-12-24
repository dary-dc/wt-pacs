// The decoded part the controller wants after each step of `steps`, at memory window `held` frames: the order the page's strip is held to.
import { Controller } from "../../../client/view/controller.js";

export function expectedAfter({ n, g, held, steps }) {
  const c = new Controller({ meta: { frameCount: n, width: 1, height: 1, ...(g > 1 && { lossy: { g } }) }, decode: Infinity, size: { width: 1, height: 1, dpr: 1 }, emit() {}, paint: async () => ({}), budget: held });
  let part = c.want();
  const want = c.store.want.bind(c.store);
  c.store.want = (order, d = order.length) => ((part = order.slice(0, d)), want(order, d));
  c.store.want(part);
  for (const i of steps) c.show(i);
  return [...new Set(part)].sort((a, b) => a - b);
}
