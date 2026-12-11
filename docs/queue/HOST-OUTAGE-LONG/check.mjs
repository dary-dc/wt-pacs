import { readFileSync } from "node:fs";
const src = readFileSync(process.argv[2], "utf8");
const pred = eval(src.slice(src.indexOf("page.waitForFunction(") + 21, src.indexOf("}, { through")) + "}");
const silence = eval("(" + src.slice(src.indexOf("function longestSilence()"), src.indexOf("\nconst args")) + ")");
const ev = (t, type, o = {}) => ({ t, type, ...o });
globalThis.__events = [ev(100, "shown", { i: 0 }), ev(200, "progress", { have: 4, total: 15 }),
  ev(53_000, "failed", { scope: "frame", reason: "the session was lost and could not be re-dialled; asked again" })];
console.log("asked-again, filled, through:", JSON.stringify(pred({ kind: "filled", through: "asked again" })));
console.log("asked-again, filled, no through:", JSON.stringify(pred({ kind: "filled", through: null })));
globalThis.__events.push(ev(70_000, "failed", { scope: "frame", reason: "decode: broken" }));
console.log("other failure, through:", JSON.stringify(pred({ kind: "filled", through: "asked again" })));
globalThis.__events.pop();
globalThis.__events.push(ev(130_000, "progress", { have: 5, total: 15 }), ev(140_000, "progress", { have: 15, total: 15, fillMs: 139_900 }));
console.log("resumed, filled:", JSON.stringify(pred({ kind: "filled", through: "asked again" })));
globalThis.performance = { now: () => 140_050, timeOrigin: 1_000_000 };
console.log("silence:", JSON.stringify(silence()));
globalThis.__events = [ev(100, "shown", { i: 0 }), ev(200, "progress", { have: 4, total: 15 }), ev(300, "progress", { have: 5, total: 15 })];
globalThis.performance = { now: () => 60_300, timeOrigin: 1_000_000 };
console.log("silence to the end:", JSON.stringify(silence()));
