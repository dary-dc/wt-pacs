// node client/decode/frame-buffer.test.mjs — the slots: claims across threads, frees, a double free, a dry decoder's wake-up.
import { Worker } from "node:worker_threads";
import { carve, claim, held, SlotLender } from "./frame-buffer.js";

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};
const port = () => ({ heard: [], postMessage(m) { this.heard.push(m.kind); } });

/** A slot is a multiple of 8 bytes, so every sample type fits its offset; a claim takes each slot once, then none is left. */
{
  const slots = carve(3, 5);
  const taken = [claim(slots), claim(slots), claim(slots)];
  check(slots.slotBytes === 8 && taken.every((s, k) => s.slot === k && s.bytes.byteOffset === 8 * k && s.bytes.length === 8), "three slots of 8 bytes, in order");
  check(taken.every((s) => s.take === 1 && held(slots, s.slot, s.take)), "each held under its first take");
  check(claim(slots) === null, "a fourth claim finds none");
}

/** Four threads claiming at once never take the same slot, and between them take every one. */
{
  const COUNT = 20000;
  const slots = carve(COUNT, 8);
  const source = `const { parentPort, workerData } = require("node:worker_threads");
import(workerData.module).then(({ claim }) => {
  const mine = [];
  for (let s = claim(workerData.slots); s; s = claim(workerData.slots)) mine.push(s.slot);
  parentPort.postMessage(mine);
});`;
  const module = new URL("./frame-buffer.js", import.meta.url).href;
  const runs = Array.from({ length: 4 }, () => new Promise((resolve, reject) => {
    const w = new Worker(source, { eval: true, workerData: { slots, module } });
    w.once("message", resolve);
    w.once("error", reject);
  }));
  const all = (await Promise.all(runs)).flat();
  check(all.length === COUNT && new Set(all).size === COUNT, `${COUNT} slots claimed once each across four threads (${all.length} claims, ${new Set(all).size} distinct)`);
  check(slots.takes.every((t) => t === 1), "each slot's take count is one");
}

/** A freed slot is no longer held, nor held again under its old take once reclaimed; freeing it twice throws, so one frame never shows another's pixels. */
{
  const slots = carve(1, 8);
  const lender = new SlotLender(slots, () => {});
  const a = claim(slots);
  lender.free(a.slot, a.take);
  check(!held(slots, a.slot, a.take), "a freed slot is not held");
  const b = claim(slots);
  check(b.slot === a.slot && b.take === a.take + 2 && !held(slots, a.slot, a.take), "taken again, it is held under a new take only");
  let threw = false;
  try {
    lender.free(a.slot, a.take);
  } catch {
    threw = true;
  }
  check(threw && held(slots, b.slot, b.take), "a free under the old take throws and leaves the new holder's slot held");
}

/** A dry decoder is answered at once when a slot is free, and else at the next free, once; a full store sheds for it. */
{
  const slots = carve(2, 8);
  let sheds = 0;
  const lender = new SlotLender(slots, () => sheds++);
  const [a, b] = [claim(slots), claim(slots)];
  const early = port();
  lender.free(a.slot, a.take);
  lender.heard({ kind: "dry" }, early);
  check(early.heard.join() === "freed" && sheds === 0, `a slot free when the decoder asks: answered at once, nothing shed (${early.heard}; ${sheds})`);
  claim(slots);
  const late = port();
  lender.heard({ kind: "dry" }, late);
  check(late.heard.length === 0 && sheds === 1, `none free: the store sheds, the decoder waits (${late.heard}; ${sheds})`);
  lender.heard({ kind: "free", slot: b.slot, take: b.take }, port());
  check(late.heard.join() === "freed", `the next free answers it (${late.heard})`);
  const c = claim(slots);
  lender.free(c.slot, c.take);
  check(late.heard.join() === "freed", "and only once");
}

console.log(failed ? `${failed} failed` : "frame slots: claims, frees, wake-ups: ok");
process.exit(failed ? 1 : 0);
