// wantOrder timed with and without a direction, and the same order by read indices; `claude/release-v0` at c03da8432a checked out at /tmp/r.
import { wantOrder } from "/tmp/r/client/view/controller.js";
// variant: read indices in place of shift(), else identical
function wantIdx(c, n, g = 1, toward = 0, held = new Set()) {
  const own = Math.floor(c / g);
  const distance = (j) => Math.max(j * g - c, c - (j * g + g - 1), 0);
  const others = [...Array(Math.ceil(n / g)).keys()].filter((j) => j !== own);
  const frames = (j) => Array.from({ length: Math.min(g, n - j * g) }, (_, k) => j * g + k).filter((i) => i !== c);
  const nearest = (a, b) => distance(a) - distance(b);
  const isBehind = (j) => Math.sign(j - own) === -toward;
  const groups = others.filter((j) => held.has(j)).sort(nearest);
  const ahead = others.filter((j) => !held.has(j) && !isBehind(j)).sort(nearest);
  const behind = others.filter((j) => !held.has(j) && isBehind(j)).sort(nearest);
  const owedBehind = (w) => Math.floor((w + 1) / 4);
  let back = groups.filter(isBehind).length, a = 0, b = 0;
  while (a < ahead.length || b < behind.length) {
    const takeBehind = a >= ahead.length || (b < behind.length && back < owedBehind(groups.length + 2));
    groups.push(takeBehind ? (back++, behind[b++]) : ahead[a++]);
  }
  return [c, ...[own, ...groups].flatMap(frames)];
}
const t = (f) => { f(); const r = []; for (let k = 0; k < 3; k++) { const s = performance.now(); f(); r.push(performance.now() - s); } return r.map((x) => x.toFixed(1)).join(" "); };
for (const n of [10000, 50000, 100000, 200000]) {
  const c = n >> 1;
  const same = JSON.stringify(wantOrder(c, n, 1, 1)) === JSON.stringify(wantIdx(c, n, 1, 1));
  console.log(n, "dir", t(() => wantOrder(c, n, 1, 1)), "| none", t(() => wantOrder(c, n, 1, 0)), "| idx", t(() => wantIdx(c, n, 1, 1)), "same", same);
}
