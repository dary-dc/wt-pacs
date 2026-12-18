// node replay.mjs <tree>: drives the tree's own Controller.show()/want() (no copy of show) over named paths; prints each step's decoded window and how many frames in it are new.
const dir = process.argv[2];
const { Controller } = await import(`${dir}/client/view/controller.js`);
const frame = (i) => ({ frameIndex: i, info: { pixels: new Uint16Array(6).buffer, width: 3, height: 2, bits: 16, components: 1, signed: false, min: 0, max: 5, exact: true, stamps: {} } });
function rig(g, budget) {
  const c = new Controller({
    meta: { frameCount: 60, width: 3, height: 2, window: { center: [3], width: [6] }, ...(g > 1 && { codec: "av1", lossy: { q: 8, g, depth: 10 }, exactSeries: "s" }) },
    decode: Infinity, size: { width: 2, height: 3, dpr: 1 }, emit: () => {}, paint: () => ({ uploaded: true }), budget,
  });
  c.client = { requestFrame: (i) => Promise.resolve(frame(i)), cancel: () => Promise.resolve(), fill: () => {} };
  return c;
}
const paths = [
  ["g 1, W 15: forward 20..26, jump back to 5 (slider), then forward", 1, 15, [20, 21, 22, 23, 24, 25, 26, 5, 6, 7, 8]],
  ["g 1, W 15: forward 20..26, jump back to 5, then back", 1, 15, [20, 21, 22, 23, 24, 25, 26, 5, 4, 3, 2]],
  ["g 8, W 32: forward 40..43, jump back to 3, then forward", 8, 32, [40, 41, 42, 43, 3, 4, 5, 6, 7]],
  ["g 1, W 15: back 30..25, Home (0, with the direction), then forward", 1, 15, [30, 29, 28, 27, 26, 25, 0, 1, 2, 3]],
  ["g 1, W 15: forward 20..26, End (59, with the direction), then back", 1, 15, [20, 21, 22, 23, 24, 25, 26, 59, 58, 57, 56]],
  ["g 1, W 15: cine forward 50..59, the wrap (60 = 0), then 1..4", 1, 15, [50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64]],
  ["g 1, W 15: back 5..0, ArrowLeft at 0 (-1 = 59), then back", 1, 15, [5, 4, 3, 2, 1, 0, -1, 58, 57, 56]],
  ["g 1, W 15: forward 20..24, a one-frame rock 23 24 23 24", 1, 15, [20, 21, 22, 23, 24, 23, 24, 23, 24]],
  ["g 8, W 32: forward 30..33, a rock over the group boundary 32 31 32 31", 8, 32, [28, 29, 30, 31, 32, 31, 32, 31, 32]],
];
for (const [name, g, w, path] of paths) {
  console.log(`== ${name}`);
  const c = rig(g, w);
  let prev = new Set();
  for (const i of path) {
    c.show(i);
    const d = c.want().slice(0, c.decodeFirst);
    const fresh = d.filter((x) => !prev.has(x)).length;
    prev = new Set(d);
    const s = [...d].sort((a, b) => a - b);
    const runs = [];
    for (const x of s) (runs.length && runs.at(-1)[1] === x - 1 ? (runs.at(-1)[1] = x) : runs.push([x, x]));
    console.log(`at ${String((i + 60) % 60).padStart(2)} window ${runs.map(([a, b]) => (a === b ? a : `${a}..${b}`)).join(" ")} | new ${fresh}`);
  }
}
