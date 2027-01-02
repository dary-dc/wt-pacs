// The ordered list's `want` message size for a window of w frames at frame c of n, still and with a direction.
// Run with the controller of `claude/ordered-list-only` at eb9e5198e4 checked out at /tmp/o.
import { wantOrder } from "/tmp/o/client/view/controller.js";
function ranges(frames) { const out = []; for (const i of frames) { const r = out.at(-1); if (r && Math.abs(i - r[1]) === 1 && (r[0] === r[1] || Math.sign(r[1] - r[0]) === i - r[1])) r[1] = i; else out.push([i, i]); } return out; }
for (const [n, c] of [[90000, 45000], [370000, 185000]]) for (const w of [4000, 8192]) for (const toward of [0, 1]) {
  const r = ranges(wantOrder(c, n, 1, toward).slice(0, w));
  console.log(n, w, toward ? "direction" : "still", r.length, "ranges", JSON.stringify({ op: "want", order: r }).length, "B");
}
