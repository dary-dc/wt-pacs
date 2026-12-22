// The stop cells of lab/waste-disk/count.mjs (claude/waste-disk b11678b9c) on the parent and the fix, interleaved:
//   node run.mjs <waste-disk tree> <parent target dir> <fix target dir> <rounds> <out.jsonl>
// Each run of count.mjs is one cell, one session, its own server; a round runs the 8 units (arm × fixture × cache) in lab/order.mjs order.
import { execFileSync } from "node:child_process";
import { appendFileSync, mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
const [tree, parentDir, fixDir, rounds, out] = process.argv.slice(2);
const { order } = await import(path.join(path.resolve(tree), "lab/order.mjs"));
const TARGET = { parent: parentDir, fix: fixDir };
const UNITS = ["parent", "fix"].flatMap((arm) => ["s164k", "s2500k"].flatMap((fx) => ["warm", "miss"].map((c) => `${arm}/${fx}/${c}`)));
const tmp = mkdtempSync(path.join(tmpdir(), "goodbye-"));
for (let round = 0; round < Number(rounds); round++) {
  let prev = null;
  for (const unit of order(UNITS, round)) {
    const [arm, fx, cache] = unit.split("/");
    const rows = path.join(tmp, `${round}-${arm}-${fx}-${cache}.jsonl`);
    execFileSync("node", [path.join(tree, "lab/waste-disk/count.mjs"), "--rounds", "1", "--only", `${fx}/${cache}/stop`, "--out", rows],
      { stdio: ["ignore", "ignore", "inherit"], env: { ...process.env, CARGO_TARGET_DIR: TARGET[arm] } });
    const row = JSON.parse(readFileSync(rows, "utf8").trim());
    const kept = { arm, campaign_round: round, campaign_unit: unit, campaign_prev: prev, ...row };
    appendFileSync(out, JSON.stringify(kept) + "\n");
    console.log(arm, fx, cache, "after close:", row.frames_read_after_close, "never sent:", row.frames_read_never_sent);
    prev = unit;
  }
}
