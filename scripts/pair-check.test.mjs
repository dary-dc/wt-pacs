// node scripts/pair-check.test.mjs — a folder of series as a host serves them: every AV1 view refused by name where the
// page would refuse its pair, and every bundle refused whose own metadata is not the series' named beside it.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { refusals } from "./pair-check.mjs";

const N = 2;
const FP = "0123456789abcdef";
const exact = { frameCount: N, codec: "htj2k", width: 4, height: 4, bitsStored: 12, signed: false, photometric: "MONOCHROME2", sourceFingerprint: FP,
  digests: { algorithm: "xxh3-64", frames: Array(N).fill("fedcba9876543210") } };
const view = (over = {}) => ({ ...exact, digests: undefined, codec: "av1", lossy: { q: 8, g: 1, depth: 12 }, exactSeries: "s", ...over });

/** An SBND v1 bundle of `frames` one-byte frames carrying `meta`: common/series-bundle/src/format.rs. */
function bundle(meta, frames = meta.frameCount) {
  const m = Buffer.from(JSON.stringify(meta));
  const head = Buffer.alloc(16 + 12 * frames);
  head.write("SBND", 0, "latin1");
  head.writeUInt32LE(1, 4);
  head.writeUInt32LE(m.length, 8);
  head.writeUInt32LE(frames, 12);
  for (let i = 0; i < frames; i++) {
    head.writeBigUInt64LE(BigInt(head.length + m.length + i), 16 + 12 * i);
    head.writeUInt32LE(1, 24 + 12 * i);
  }
  return Buffer.concat([head, m, Buffer.alloc(frames)]);
}

/** A folder holding each `[id, served metadata, bundle's own metadata]`, as scripts/demo-series.sh leaves it. */
function folder(series) {
  const dir = mkdtempSync(path.join(tmpdir(), "pair-check-"));
  for (const [id, meta, own = meta] of series) {
    writeFileSync(path.join(dir, `${id}.metadata.json`), JSON.stringify(meta));
    writeFileSync(path.join(dir, `${id}.sbnd`), bundle(own));
  }
  return dir;
}
const study = [["s", exact], ["s-level", { ...exact, resolutionPreview: { level: 1 } }, { ...exact, resolutionPreview: { level: 1 }, frameCount: 2 * N }], ["s-q8-g1", view()]];
const check = (series) => {
  const dir = folder(series);
  try {
    return refusals(dir);
  } finally {
    rmSync(dir, { recursive: true });
  }
};

/** A study as the demo makes it: its exact series, its level series (whose bundle holds twice the frames) and a view: nothing refused. */
assert.deepEqual(check(study), []);

/** A view under the wrong name: its metadata file is right, its bundle another view's; neither metadata file shows it, the bundle does. */
assert.deepEqual(check([...study, ["s-q8-g8", view({ lossy: { q: 8, g: 8, depth: 12 } }), view()]]),
  [{ id: "s-q8-g8", why: 'its bundle carries lossy {"q":8,"g":1,"depth":12}, its metadata {"q":8,"g":8,"depth":12}' }]);
assert.deepEqual(check([["s", exact], ["s-q8-g1", view(), view({ sourceFingerprint: "aaaaaaaaaaaaaaaa", exactSeries: "t" })]]).map((r) => r.why),
  ['its bundle carries sourceFingerprint "aaaaaaaaaaaaaaaa", its metadata "0123456789abcdef"']);

/** Each naming field alone refuses a bundle: one of another codec, or naming another exact series, under this view's name. */
assert.deepEqual(check([...study.slice(0, 2), ["s-q8-g1", view(), view({ codec: "htj2k" })]]),
  [{ id: "s-q8-g1", why: 'its bundle carries codec "htj2k", its metadata "av1"' }]);
assert.deepEqual(check([...study.slice(0, 2), ["s-q8-g1", view(), view({ exactSeries: "t" })]]),
  [{ id: "s-q8-g1", why: 'its bundle carries exactSeries "t", its metadata "s"' }]);

/** An exact series under the wrong name is refused the same way, before its frames' digests would fail one by one. */
assert.deepEqual(check([["s", exact, { ...exact, sourceFingerprint: "aaaaaaaaaaaaaaaa" }]]).map((r) => r.id), ["s"]);

/** A view whose exact series is of another source is refused with the page's own words. */
assert.deepEqual(check([["s", { ...exact, sourceFingerprint: "aaaaaaaaaaaaaaaa" }], ["s-q8-g1", view()]]),
  [{ id: "s-q8-g1", why: 'refused: exact series "s" is not shown to be of this source: sourceFingerprint aaaaaaaaaaaaaaaa, not 0123456789abcdef' }]);
assert.match(check([["s", { ...exact, digests: undefined }], ["s-q8-g1", view()]])[0].why, /has no xxh3-64 frame digests/);

/** A view whose exact series is not in the folder, or whose metadata is malformed, is refused by name. */
assert.deepEqual(check([["s-q8-g1", view()]]), [{ id: "s-q8-g1", why: 'its exact series "s" is not here' }]);
assert.match(check([["s", exact], ["s-q8-g1", view({ codec: "htj2k" })]])[0].why, /optimal-quality series of codec "htj2k"/);

/** Metadata with no bundle beside it, or a bundle with no metadata, is not served (scripts/series-root.sh), so it is not checked. */
{
  const dir = folder([["s", exact]]);
  writeFileSync(path.join(dir, "s-q8-g1.metadata.json"), JSON.stringify(view({ exactSeries: "gone" })));
  writeFileSync(path.join(dir, "t.sbnd"), bundle(exact));
  assert.deepEqual(refusals(dir), []);
  writeFileSync(path.join(dir, "s.sbnd"), JSON.stringify(exact));
  assert.deepEqual(refusals(dir), [{ id: "s", why: "is not a series bundle" }]);
  rmSync(dir, { recursive: true });
}

/** From the command line: one line a refusal and exit 1; none, exit 0. */
{
  const run = (series) => {
    const dir = folder(series);
    try {
      return { code: 0, out: execFileSync("node", [new URL("./pair-check.mjs", import.meta.url).pathname, dir], { encoding: "utf8" }) };
    } catch (e) {
      return { code: e.status, out: e.stdout };
    } finally {
      rmSync(dir, { recursive: true });
    }
  };
  assert.deepEqual(run(study), { code: 0, out: "" });
  assert.deepEqual(run([["s-q8-g1", view()]]), { code: 1, out: 's-q8-g1 refused: its exact series "s" is not here\n' });
}
/** scripts/demo-series.sh's own loop leaves out each refused series whole, bundle and metadata, then each view its removal
 * orphans, and names every one; a study with nothing refused is left whole. */
{
  const loop = readFileSync(new URL("./demo-series.sh", import.meta.url), "utf8").match(/^until refused=[\s\S]*?^done$/m)[0];
  const dir = folder([["s", exact, { ...exact, sourceFingerprint: "aaaaaaaaaaaaaaaa" }], ...study.slice(1), ["t", exact], ["t-q8-g1", view({ exactSeries: "t" })]]);
  try {
    execFileSync("bash", ["-c", `set -euo pipefail\n${loop}`], { timeout: 10_000, env: { ...process.env, ROOT: new URL("..", import.meta.url).pathname, OUT: dir } });
    assert.deepEqual(readdirSync(dir).sort(),
      ["refused", "s-level.metadata.json", "s-level.sbnd", "t-q8-g1.metadata.json", "t-q8-g1.sbnd", "t.metadata.json", "t.sbnd"]);
    assert.equal(readFileSync(path.join(dir, "refused"), "utf8"),
      's refused: its bundle carries sourceFingerprint "aaaaaaaaaaaaaaaa", its metadata "0123456789abcdef"\ns-q8-g1 refused: its exact series "s" is not here\n');
  } finally {
    rmSync(dir, { recursive: true });
  }
}
console.log("ok: every pair the page would refuse, and every bundle not its metadata's, refused by name and left out");
