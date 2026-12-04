// round_headless.sh --plan's browser half: round_plan.mjs's whole round in quick mode on DIR's synthetic pair; with
// `round2`, round 2's phone cells (3, W, M, S; M at budgets 6 and 19 of 20, so its groups bind); with `desktop`, cell D
// through desktop_adb.sh, a fresh headless Chromium before every load. docs/phone-rows/round-2.md §The dry run
import { execFileSync, spawn } from "node:child_process";
import { chmodSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { heldFrames } from "./round.mjs";
import { roundPlan } from "./round_plan.mjs";

const ROOT = new URL("../..", import.meta.url).pathname;
const dir = process.argv[2];
let failed = 0;
const check = (ok, claim) => (console.log(`${ok ? "ok" : "FAIL"}: ${claim}`), ok || (failed += 1));

const run = `${dir}/plan-run`;
mkdirSync(`${run}/bin`, { recursive: true });
const commit = execFileSync("git", ["-C", ROOT, "rev-parse", "HEAD"]).toString().trim();
const mode = process.argv[3];
const round2 = mode === "round2" || mode === "desktop";
const views = ["synth-q8-g8", "synth-q8-g8"];
const named = { round2: ["3", "W", "M", "S"], desktop: ["D"] }[mode];
const plan = round2
  ? await roundPlan({ dir, run, dial: "127.0.0.1", views, counts: { pairs: 2, dragPairs: 1, storeRounds: 1 }, cells: named, commit })
  : await roundPlan({ dir, run, dial: "127.0.0.1", views, quick: true, commit });
// round-2.md's dry run: the round's 10 s cine, and the most steps 20 frames allow; a short gap.
const meta = JSON.parse(readFileSync(`${dir}/${views[0]}.metadata.json`));
if (round2) {
  Object.assign(plan, { gapS: 2 }).blocks[0].loads.forEach((l, k) => {
    if (l.seq === "view" && l.cell !== "M") Object.assign(l, { steps: 9, cineS: 10 });
    if (l.cell !== "M") return;
    const budget = [6, 19, 19, 6][k % 4];
    Object.assign(l, { budget, arm: `${l.view} ${budget}`, steps: Math.floor((heldFrames(meta, budget) - 1) / 2), url: l.url.replace(/&budget=\d+/, `&budget=${budget}`) });
  });
}
writeFileSync(`${run}/plan.json`, JSON.stringify(plan));
writeFileSync(`${run}/bin/adb`, `#!/bin/sh\necho "$*" >> ${run}/adb.log\n`);
chmodSync(`${run}/bin/adb`, 0o755);
const loads = plan.blocks[0].loads;

const fresh = round2 ? ["--fresh-chrome", "--beacon", `${run}/beacon.jsonl`] : [];
const chromium = createRequire(import.meta.url)("playwright").chromium;
const desktop = { ADB: `${ROOT}lab/devices/desktop_adb.sh`, CHROME: chromium.executablePath(), CHROME_FLAGS: `--headless=new${process.getuid() === 0 ? " --no-sandbox" : ""}`, DESKTOP_PROFILE: `${run}/profile` };
const env = { ...process.env, PATH: `${run}/bin:${process.env.PATH}`, ...(mode === "desktop" && desktop) };
const host = spawn("python3", ["lab/devices/round.py", `${run}/plan.json`, `${run}/out`, "--bind", "127.0.0.1", "--port", "8780", ...fresh],
  { cwd: ROOT, env, stdio: ["ignore", "pipe", "inherit"] });
process.on("exit", () => host.kill("SIGTERM"));
await new Promise((resolve, reject) => {
  host.stdout.on("data", (d) => /press Start/.test(d) && resolve());
  host.once("exit", (c) => reject(new Error(`round.py exited ${c}`)));
});
// Cell D's Chrome is desktop_adb.sh's from the first load: opened on /next, which is what Start does.
const adbDesktop = (...a) => execFileSync(desktop.ADB, ["shell", ...a], { env });
const browser = mode === "desktop" ? null : await chromium.launch();
if (browser) {
  const tab = await browser.newPage();
  await tab.goto("http://127.0.0.1:8780/");
  await tab.click("#start");
} else adbDesktop("am", "start", "-d", "http://127.0.0.1:8780/next");
const events = () => (existsSync(`${run}/out/round.jsonl`) ? readFileSync(`${run}/out/round.jsonl`, "utf8").trim().split("\n").map(JSON.parse) : []);
const t0 = Date.now();
while (!events().some((e) => e.event === "round ended") && Date.now() - t0 < 900000) await new Promise((r) => setTimeout(r, 500));
if (browser) await browser.close();
else adbDesktop("am", "force-stop", "com.android.chrome");

const records = existsSync(`${run}/beacon.jsonl`) ? readFileSync(`${run}/beacon.jsonl`, "utf8").trim().split("\n").map(JSON.parse) : [];
const of = (k, kind) => records.filter((r) => r.step === k && r.kind === kind);
const verdicts = loads.map((_, k) => of(k, "verdict")[0]);
const cells = Object.groupBy(loads.map((l, k) => ({ ...l, k })), (l) => `${l.cell}${l.counted === false ? " warm-up" : ""}${l.drift ? " drift" : ""}`);
check(events().some((e) => e.event === "round ended"), `one press runs the round's ${loads.length} loads to the end`);
for (const [cell, ls] of Object.entries(cells)) {
  const bad = ls.filter((l) => !verdicts[l.k]?.ok);
  check(!bad.length, `cell ${cell}: ${ls.length - bad.length} of ${ls.length} loads ok${bad.map((l) => `; ${l.k} ${l.arm}: ${verdicts[l.k]?.why ?? "no verdict"}`).join("")}`);
}
const bench = loads.flatMap((l, k) => (l.bench ? [[l, of(k, "bench")[0]]] : []));
check(bench.every(([l, b]) => b?.decoders === l.decoders && b.codec === (l.arm.startsWith("htj2k") ? "htj2k" : "av1")), "each cell 1 arm benches its codec on its decoder count");
const byArm = (arm) => loads.flatMap((l, k) => (l.cell === "2" && l.arm === arm && l.counted ? [of(k, "load")[0]] : []));
check(byArm("B").every((r) => r && r.exactSeries === null && r.lossy === null), "arm B fills the exact series alone");
check(["A", "C1", "C2"].every((a) => byArm(a).every((r) => r?.lossy)), "arms A, C1 and C2 fill the view");
const arm = (a) => loads.flatMap((l, k) => (l.cell === "2" && l.arm === a ? [k] : []));
check(arm("C2").every((k) => of(k, "exactFill")[0]?.frames.every((f) => f.exact === true)), "each C2 load fills the whole exact series, every frame exact");
check(arm("C1").every((k) => of(k, "label").some((x) => x.quality === "lossless")), "each C1 press reaches the exact frame");
if (round2) {
  const relaunched = events().filter((e) => e.event === "relaunch" || e.event === "relaunch skipped").map((e) => e.after);
  const expected = loads.flatMap((l, k) => (k + 1 < loads.length && !loads[k + 1].sameRenderer ? [k] : []));
  check(JSON.stringify(relaunched) === JSON.stringify(expected), `a relaunch after loads ${expected} (each before a load not on the same renderer), got ${relaunched}`);
  if (mode === "desktop") check(events().filter((e) => e.event === "relaunch").every((e) => e.pid), "each relaunch finds the new Chrome's process");
  const memory = (k) => of(k, "memory")[0];
  check(loads.every((l, k) => memory(k)?.window === heldFrames(meta, l.budget) && memory(k)?.budget === l.budget && ["maxTextureSize", "renderer", "timerQuery"].every((f) => f in memory(k))),
    `each load records its window (the frames its fill holds), budget, MAX_TEXTURE_SIZE, renderer and timer query: ${loads.map((l, k) => `${l.cell} ${l.budget}:${memory(k)?.window}`)}`);
  check(loads.every((l, k) => of(k, "load")[0]?.received === memory(k)?.window), `each load fills to its window: ${loads.map((l, k) => `${l.arm}:${of(k, "load")[0]?.received}`)}`);
  const viewLoads = loads.map((l, k) => ({ ...l, k })).filter((l) => l.seq === "view");
  check(viewLoads.every((l) => of(l.k, "frameChange")[0]?.steps.length === 2 * l.steps && of(l.k, "cine").length === 2), "each view load runs its steps and cine, idle and busy, at its size");
  const phases = (k) => of(k, "thread").map((t) => t.phase);
  check(viewLoads.every((l) => JSON.stringify(phases(l.k)) === JSON.stringify(["fill", "steps idle", "steps busy", "cine idle", "cine busy"])), `each view load times the view's thread per phase: ${viewLoads.map((l) => phases(l.k).length)}`);
  const cinePaints = (k) => of(k, "thread").filter((t) => t.phase.startsWith("cine")).map((t) => t.paints);
  check(viewLoads.every((l) => cinePaints(l.k).every((p) => p.length > 0 && p.every(([drawn, ms]) => drawn > 0 && ms >= 0))), "each cine phase keeps each paint's time on the painting thread");
  check(viewLoads.every((l) => of(l.k, "thread").every((t) => Array.isArray(t.gaps) && t.spanMs > 0)), "each phase keeps the view thread's long gaps and its span");
  const drags = loads.map((l, k) => ({ ...l, k })).filter((l) => l.cell === "W");
  check(drags.every((l) => of(l.k, "drag")[0]?.moves.length >= 20 && of(l.k, "drag")[0].moves.every((m) => m.ms >= 0 && typeof m.filling === "boolean")),
    `each cell W load drags 20 moves at least, each painted and marked in or after the fill: ${drags.map((l) => of(l.k, "drag")[0]?.moves.length)}`);
  const stored = loads.map((l, k) => ({ ...l, s: of(k, "store")[0] })).filter((l) => l.cell === "S");
  if (named.includes("S")) check(stored.length === 3 && stored.every(({ arm, s }) => s?.arm === arm && !s.error && (arm === "none" || (s.writes.length === s.frames && s.frames === meta.frameCount && s.fillEnd > 0))),
    `each cell S load writes every frame of its fill by its arm, none by arm none: ${stored.map(({ arm, s }) => `${arm} ${s?.writes?.length ?? "-"}/${s?.frames ?? "-"}${s?.error ? ` ${s.error}` : ""}`)}`);
  check(loads.every((l, k) => of(k, "drain").some((d) => d.path === "post")), "every load's last batch posted");
  check(loads.every((l, k) => of(k, "firstPicture").length === 1 && of(k, "firstPicture")[0].at > Math.min(...records.filter((r) => r.step === k).map((r) => r.at))), "each load records one first picture, after its first record");
  check(loads.every((l) => (["3", "D", "W"].includes(l.cell) && l.view === "worker") === l.url.includes("&opts=")), "the worker loads of cells 3, D and W, and only they, carry the start's fix");
  const read = execFileSync("python3", ["lab/devices/round_read.py", mode === "desktop" ? "--desktop" : "--phone", run], { cwd: ROOT }).toString();
  const want = mode === "desktop" ? ["desktop, cell D: 2 pairs"] : ["phone, cell 3: 2 pairs", "phone, cell W: 1 pairs", "phone, cell S, decoded: n 1"];
  check(want.every((w) => read.includes(w)) && /^(phone|desktop): (worker|page|tie|not decided)$/m.test(read), `round_read.py reads the rows to a verdict:\n${read}`);
  check(read.includes(`code: ${loads.length} loads; each asked for its code and was answered the commit's`), "each load asks the dev servers for its scripts and WASM, and each is the commit's");
} else check(loads.every((l, k) => l.cell !== "3" || (of(k, "frameChange")[0]?.steps.length === 6 && of(k, "cine").length === 2)), "each cell 3 load runs its steps and cine, idle and busy");
console.log(failed ? `round plan headless: ${failed} FAILED` : "round plan headless: every claim holds");
process.exit(failed ? 1 : 0);
