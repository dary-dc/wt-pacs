/** The release round's half in the view worker, `lab.check`'s module: what was stepped to, what was painted and where it came from. docs/phone-rows/round-3-release.md */
import { now } from "../../client/view/clock.js";

let shows = [];
let paints = [];

/** From now on every step and every paint is kept until `read`: a step as `[frame, at, held then]`, a paint as `[frame, drawn, ms, "cache" | "wire", begun]`. */
export function watch({ controller }) {
  const show = controller.show.bind(controller);
  controller.show = (i) => {
    shows.push([i, now(), controller.store.has(i)]);
    return show(i);
  };
  const { paint } = controller;
  controller.paint = async (frame, display, options) => {
    const [i, begun] = [controller.current, now()];
    const p = await paint(frame, display, options);
    paints.push([i, p.drawn, p.ms, frame?.info.stamps?.cacheRead ? "cache" : "wire", begun]);
    return p;
  };
}

/** What was kept since the last `read`, and the first picture's paint, epoch ms: frame 0's while it is held, else (a level picture its whole replaced) the controller's first shown. */
export function read({ controller }) {
  const first = controller.store.get(0)?.painted ?? (controller.firstShownMs === null ? null : controller.issuedAt + controller.firstShownMs);
  const kept = { shows, paints, firstPainted: first, held: [...controller.store.keys()].length };
  shows = [];
  paints = [];
  return kept;
}
