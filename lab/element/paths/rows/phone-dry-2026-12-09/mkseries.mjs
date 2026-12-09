import { execFileSync, spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
const ROOT = new URL("../../../../../", import.meta.url).pathname; const BUILD = ROOT + "ingest/.build"; const T = process.argv[2]; const [N, W, H, FPS] = [24, 160, 120, 10];
/** A moving ramp, each frame distinct, 8-bit grey. */
const set = path.join(T, "set");
mkdirSync(set);
for (let i = 0; i < N; i++) {
  const px = Buffer.alloc(W * H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) px[y * W + x] = (x * 2 + y + i * 9) % 256;
  writeFileSync(path.join(set, `${String(i).padStart(3, "0")}.raw`), px);
  writeFileSync(path.join(set, `${String(i).padStart(3, "0")}.sha256`), `${createHash("sha256").update(px).digest("hex")}\n`);
}
writeFileSync(path.join(set, "metadata.json"), JSON.stringify({ frameCount: N, width: W, height: H, channels: 1, bitsStored: 8, signed: false, min: 0, max: 255, frameTimeMs: 1000 / FPS }));
const series = path.join(T, "series");
mkdirSync(series);
for (const [id, more] of [["ramp", ["--codec", "htj2k"]], ["ramp-e8", ["--lossy", "8", "8", "--grey8", "420", "--exact-series", "ramp"]]]) {
  execFileSync(process.env.PYTHON ?? "python3", [path.join(ROOT, "lab/av1/tools/ingest_coded.py"), BUILD, set, path.join(T, id), "--jobs", "2", ...more], { stdio: ["ignore", "ignore", "inherit"] });
  execFileSync(path.join(ROOT, "target/release/pack-series"), ["--metadata", path.join(T, id, "metadata.json"), "--frames", path.join(T, id), "--output", path.join(series, `${id}.sbnd`)], { stdio: "ignore" });
  execFileSync("cp", [path.join(T, id, "metadata.json"), path.join(series, `${id}.metadata.json`)]);
}
