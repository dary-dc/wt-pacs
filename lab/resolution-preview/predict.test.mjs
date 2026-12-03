import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { test } from "node:test";
import { frameBytes, model } from "./predict.mjs";

/** The index is read as the bundle's writer lays it out: 16-byte header, then offset u64 and length u32 a frame. */
test("frameBytes reads each frame's length from the index", () => {
  const lengths = [5, 300, 70000];
  const b = Buffer.alloc(16 + 12 * lengths.length);
  b.write("SBND", 0, "latin1");
  b.writeUInt32LE(1, 4);
  b.writeUInt32LE(0, 8);
  b.writeUInt32LE(lengths.length, 12);
  lengths.forEach((n, i) => { b.writeBigUInt64LE(BigInt(1000 + i), 16 + 12 * i); b.writeUInt32LE(n, 16 + 12 * i + 8); });
  const f = path.join(mkdtempSync(path.join(tmpdir(), "sbnd-")), "x.sbnd");
  writeFileSync(f, b);
  assert.deepEqual(frameBytes(f), lengths);
});

/** §5 on dbts_b1 as the protocol derives it: G_V 36 and G_R 42 Mbit/s with 16 view decodes (R2); CLEAN puts R ahead, LTE V. */
test("the model reproduces the protocol's lines and sides on dbts_b1", () => {
  const b = 2.148e6, w = 15;
  const bytes = { w, view: 0.2161 * b * 16, prefixes: 0.271 * b * w, exact: b * w, k: 0.544e6, level0: 0.271 * b, exact0: b };
  const d = { V: 103.6, E: 23.1 };
  const clean = model({ C: 300, G: 88_000, Gv: 88_000, rtt: 2, d, b: bytes });
  assert.equal(Math.round(clean.lines.GV / 1000), 36);
  assert.equal(Math.round(clean.lines.GR / 1000), 42);
  assert.ok(clean.viewable.R / clean.viewable.V < 0.7, "R faster above G_R");
  const lte = model({ C: 300, G: 15_000, Gv: 15_000, rtt: 38, d, b: bytes });
  assert.ok(lte.viewable.R / lte.viewable.V > 1.1, "V faster below G_V");
  assert.ok(lte.exact.R >= lte.exact.E, "R ends exact no sooner than E");
  assert.ok(clean.first.R < clean.first.V, "R's first picture on a fast link");
  assert.equal(lte.viewable.R, 300 + 38 + (8 * bytes.prefixes) / 15_000, "R pays the metadata round trip");
  const fast = model({ C: 0, G: 1e9, Gv: 1e9, rtt: 0, d, b: bytes });
  assert.equal(fast.exact.R, w * (d.E / 4 + d.E), "R decodes each frame twice: its level, then whole");
});
