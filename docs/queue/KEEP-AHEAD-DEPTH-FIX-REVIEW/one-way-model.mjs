// The K2O tree's want, step by step, against §9's definition: the keep part only after two one-frame steps the same way; a turn or a jump drops it.
// node one-way-model.mjs TREE
import assert from "node:assert/strict";
const T = process.argv[2];
const { Controller, decodedCount, openingWant, wantOrder } = await import(`${T}/client/view/controller.js`);
const { PRESETS } = await import(`${T}/client/view/presets.js`);
const { SERIES, trace } = await import(`${T}/lab/view-dk/trace.mjs`);
const preset = PRESETS["keep-2s-one-way"];
let checked = 0, kept = 0;
const make = (meta, budget, emit) => new Controller({ meta, ...preset, budget, emit, size: { width: 1, height: 1, dpr: 1 }, paint: async () => ({}) });
for (const s of SERIES) {
  const at = s.name;
  const cut = (order) => decodedCount(order, Math.min(preset.decode, s.budget), s.g);
  const log = await trace({ make, opening: (n, w, g) => openingWant(n, preset, w, g) }, s);
  const first = wantOrder(0, s.n, s.g);
  assert.equal(log[0], `open ${first.slice(0, cut(first)).join()}`, `${at}: the opening want is N's`);
  let [current, last, toward, turned, held, same] = [0, 0, 0, true, new Set(), 0];
  for (const line of log.slice(1)) {
    const [kind, rest] = [line.slice(0, line.indexOf(" ")), line.slice(line.indexOf(" ") + 1)];
    if (kind === "show") {
      const step = Number(rest) - current, sign = Math.sign(step);
      if (sign) {
        same = Math.abs(step) !== 1 ? 0 : sign === last ? same + 1 : 1;
        [turned, toward, last] = [sign !== last && Math.abs(step) === 1, sign === last ? sign : toward, sign];
      }
      current = Number(rest);
    }
    if (kind !== "want") continue;
    const [sent] = rest.split(" | ");
    const order = wantOrder(current, s.n, s.g, toward, turned ? held : new Set());
    const keeps = s.budget < s.n && same >= 2;
    assert.equal(sent, (keeps ? order : order.slice(0, cut(order))).join(), `${at} at ${current} (same-way steps ${same})`);
    checked++; kept += keeps;
    held = new Set(order.slice(0, cut(order)).map((i) => Math.floor(i / s.g)));
  }
}
console.log(`K2O want matches §9's definition: ${checked} wants checked, ${kept} with the keep part`);
