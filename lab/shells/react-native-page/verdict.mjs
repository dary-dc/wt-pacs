// One row per check per round from the runner's files: node verdict.mjs OUT android|ios
// Checks and mutants: docs/app/evidence/react-native-runs-the-page.md §10.
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const [out, system] = process.argv.slice(2);
const json = (p) => {
  if (!existsSync(p)) return null;
  try {
    return JSON.parse(readFileSync(p, "utf8"));
  } catch {
    return { unreadable: readFileSync(p, "utf8").slice(0, 200) };
  }
};
const lines = (p) => (existsSync(p) ? readFileSync(p, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l)) : []);
const PLAY_MIN = 0.5;

function fill(r) {
  const n = r?.n ?? 0;
  const stepped = new Set((r?.shown ?? []).map((s) => s.i));
  const played = r?.played ?? [];
  const inOrder = played.every((p, k) => k === 0 || p.i === (played[k - 1].i + 1) % n);
  const deliveries = Object.values(r?.deliveries ?? {});
  return {
    filled: r?.progress?.have === n && n > 0,
    stepped: stepped.size === n && n > 0,
    played: played.length,
    inOrder,
    delivered: deliveries.reduce((s, k) => s + k, 0),
    deliveredTwiceOrMore: deliveries.filter((k) => k > 1).length,
  };
}

function frames(r) {
  const c = r?.checks ?? [];
  return {
    checked: c.length,
    digestEqual: c.filter((x) => x.digestEqual).length,
    sameMemory: c.filter((x) => x.sameMemory).length,
    paintedExact: c.filter((x) => x.paintedWrong === 0).length,
    paintedMaxDelta: Math.max(0, ...c.map((x) => x.paintedMaxDelta ?? 0)),
  };
}

// Before the first launch since the install the uid has no history, so its unread reading there is taken as 0.
function bytes(dir, round) {
  const at = Object.fromEntries(lines(join(dir, "received.jsonl")).map((r) => [r.at, r.rb]));
  const before = at.before === "unread" && round === "1" ? 0 : at.before;
  const read = (v) => typeof v === "number";
  return { before: at.before, hold: at.hold, received: read(before) && read(at.hold) ? at.hold - before : null };
}

function socket(dir, round) {
  const rows = lines(join(dir, "sockets.jsonl"));
  if (system === "android") {
    const held = (who) => rows.filter((x) => x.who === who && x.held && x.local).length;
    return { app: held("app"), mutant: held("mutant-zygote"), ...bytes(dir, round) };
  }
  const packets = existsSync(join(dir, "packets.txt")) ? readFileSync(join(dir, "packets.txt"), "utf8") : "";
  const ports = new Set([...packets.matchAll(/\.(\d+) > [\d.]+\.\d+:/g)].map((m) => Number(m[1])));
  const matched = (who) => rows.filter((x) => x.who === who && ports.has(x.port)).length;
  return { app: matched("app"), mutant: matched("mutant-springboard"), sourcePorts: [...ports] };
}

const rounds = existsSync(out) ? readdirSync(out).filter((d) => /^\d+$/.test(d)).sort() : [];
for (const round of rounds) {
  const dir = join(out, round);
  const run = (name) => json(join(dir, `run-${name}.json`));
  const counted = run("counted");
  const row = (check, holds, mutantFails, detail) => console.log(JSON.stringify({ system, round, check, holds, mutantFails, ...detail }));
  const f = fill(counted);
  const fr = frames(counted);
  const want = fill(run("want"));
  const flip = frames(run("flip"));
  const copy = frames(run("copy"));
  const shader = frames(run("shader"));
  const s = socket(dir, round);
  const n = counted?.n || NaN;
  row("C1 runtime", counted?.loaded === true, null, { missing: counted?.missing, thread: counted?.thread, pageThread: counted?.pageThread, renderer: counted?.renderer });
  row("C2 socket in the app", s.app > 0 && (system === "ios" || s.received > 0), s.mutant === 0, s);
  row("C3 filled, stepped, played", f.filled && f.stepped && f.played >= PLAY_MIN * 30 && f.inOrder, !want.filled, { ...f, mutant: want });
  row("C4 hash equals the server's", fr.checked === n && fr.digestEqual === n, flip.checked > 0 && flip.digestEqual < flip.checked, { ...fr, mutant: flip });
  row("C5 no copy into the runtime", fr.checked === n && fr.sameMemory === n, copy.checked > 0 && copy.sameMemory === 0, { sameMemory: fr.sameMemory, mutant: copy });
  row("C6 painted equals decoded", fr.checked === n && fr.paintedExact === n, shader.checked > 0 && shader.paintedExact < shader.checked, { paintedExact: fr.paintedExact, maxDelta: fr.paintedMaxDelta, mutant: shader });
  row("errors", Boolean(counted) && counted.errors.length === 0, null, { errors: counted?.errors, done: json(join(dir, "done.json")) });
}
if (!rounds.length) console.log(JSON.stringify({ system, error: "no rounds" }));
