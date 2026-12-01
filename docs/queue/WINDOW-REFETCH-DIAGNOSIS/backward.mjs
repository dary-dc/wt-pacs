// The backward waits (WINDOW-WHOLE-GROUPS-MEASURE-3 o1) on the timed stand-in: copy this and timed.mjs into `.probe/` of a tree,
// then `node .probe/backward.mjs PER_FRAME_MS`. A backward entry lands on a group's last frame, which decodes only after the
// whole group has crossed; when a group's wire time exceeds the seven-step lead, each entry (31, 23, 15, 7) waits.
// Exits 1 while any backward step waits: at 1fdb51eb it fails at PER_FRAME_MS 300 (waits at 31, 23, 15, 7, ~0.4 s each, 40 frames) and passes at 74.
import { world, walk } from "./timed.mjs";
const perFrame = Number(process.argv[2] ?? 300);
const n = 50;
const w = await world("b", { n, g: 8, budget: 15, perFrame, oneWay: 19, decodeMs: 60 });
while (w.wire.length < 15) await new Promise((r) => setTimeout(r, 10));
await walk(w, Array.from({ length: n }, (_, i) => i), 300);
const back = await walk(w, Array.from({ length: n }, (_, i) => n - 1 - i), 300);
console.log(`per frame ${perFrame} ms: backward waits ${JSON.stringify(back.waits)}, frames ${back.frames.length}`);
process.exit(back.waits.length ? 1 : 0);
