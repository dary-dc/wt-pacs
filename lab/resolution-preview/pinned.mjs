import { readFileSync } from "node:fs";
import { memoryWindow } from "../../client/view/controller.js";

/** Frames the view's fill holds from frame 0, where fewer than the exact series' window: measured, PREVIEW-RUN's smoke (§10, 6). */
const VIEW_HELD = { dbts_c1: 48 };

/** The pinned set's size: the exact series' memory window, capped at the series and at what the view holds. */
export function pinned(dir, set) {
  const m = JSON.parse(readFileSync(`${dir}/${set}.metadata.json`));
  return Math.min(m.frameCount, memoryWindow(m), VIEW_HELD[set] ?? Infinity);
}
