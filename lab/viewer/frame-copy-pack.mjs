// Exploratory, node: the pack of one unsplit 10-bit plane of dbts_b1's size as place() does it, against a native copy and a range pass.
// docs/client/evidence/copying-a-frame-out-of-the-decoder.md §1     node lab/viewer/frame-copy-pack.mjs [RUNS]
const W = 2560, H = 3328, N = W * H, R = +process.argv[2] || 15;
const src = new Uint16Array(N * 1.5); for (let i = 0; i < N; i++) src[i] = (i * 7919) & 1023; src.fill(512, N);
function place(out, heap, offset) { const r = { min: Infinity, max: -Infinity }; for (let y = 0; y < H; y++) { let s = y * W, o = y * W; for (let x = 0; x < W; x++, s++, o++) { const v = ((out[o] & 0xffff) | heap[s]) - offset; out[o] = v; if (v < r.min) r.min = v; if (v > r.max) r.max = v; } } return r; }
function range(a) { let mn = Infinity, mx = -Infinity; for (let i = 0; i < a.length; i++) { const v = a[i]; if (v < mn) mn = v; if (v > mx) mx = v; } return [mn, mx]; }
const t = (f) => { const a = performance.now(); f(); return performance.now() - a; };
const med = (xs) => xs.sort((a, b) => a - b)[xs.length >> 1];
const res = { fresh_alloc_touch_25_6MB: [], place_fresh_out: [], place_kept_out: [], native_copy_fresh: [], native_copy_plus_range: [], range_only: [] };
const kept = new Uint16Array(N);
for (let r = 0; r < R; r++) {
  res.fresh_alloc_touch_25_6MB.push(t(() => { const b = new Uint8Array(N * 3); b.fill(1); }));
  res.place_fresh_out.push(t(() => place(new Uint16Array(new ArrayBuffer(N * 2)), src, 0)));
  res.place_kept_out.push(t(() => { kept.fill(0); place(kept, src, 0); }));
  res.native_copy_fresh.push(t(() => src.slice(0, N)));
  res.native_copy_plus_range.push(t(() => range(src.slice(0, N))));
  res.range_only.push(t(() => range(src.subarray(0, N))));
}
for (const [k, v] of Object.entries(res)) console.log(k.padEnd(26), med(v).toFixed(1), "ms");
