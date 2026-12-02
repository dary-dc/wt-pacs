/** The release round's half in the view worker, `lab.check`'s module: what was stepped to, what was painted and where it came from. docs/phone-rows/round-3-release.md */
import { now } from "../../client/view/clock.js";

let shows = [];
let paints = [];

/** From now on every step and every paint is kept until `read`: a step as `[frame, at, held then]`, a paint as `[frame, drawn, ms, "cache" | "wire"]`. */
export function watch({ controller }) {
  const show = controller.show.bind(controller);
  controller.show = (i) => {
    shows.push([i, now(), controller.store.has(i)]);
    return show(i);
  };
  const { paint } = controller;
  controller.paint = async (frame, display, options) => {
    const i = controller.current;
    const p = await paint(frame, display, options);
    paints.push([i, p.drawn, p.ms, frame?.info.stamps?.cacheRead ? "cache" : "wire"]);
    return p;
  };
}

/** What was kept since the last `read`, and frame 0's first paint, epoch ms, while it is held. */
export function read({ controller }) {
  const kept = { shows, paints, firstPainted: controller.store.get(0)?.painted ?? null, held: [...controller.store.keys()].length };
  shows = [];
  paints = [];
  return kept;
}
