import fs from "node:fs";
const [repo, S] = process.argv.slice(2);
const { paintReference } = await import(`${repo}/client/paint/reference.js`);
globalThis.fetch = async (f) => new Response(fs.readFileSync(f));
const meta = JSON.parse(fs.readFileSync(`${S}/art/demo/dbts_a1.metadata.json`));
const cells = JSON.parse(fs.readFileSync(`${S}/lvp/cells.json`));
const diff = (a, b) => { let w = 0, n = 0; for (let k = 0; k < a.length; k++) { const d = Math.abs(a[k] - b[k]); if (d) n++; if (d > w) w = d; } return { worst: w, count: n, of: a.length }; };
cells.forEach((c, i) => {
  const b = fs.readFileSync(c.raw);
  const View = meta.bitsStored <= 8 ? Uint8Array : meta.signed ? Int16Array : Uint16Array;
  const samples = new View(b.buffer, b.byteOffset, b.byteLength / View.BYTES_PER_ELEMENT);
  const ref = paintReference({ width: meta.width, height: meta.height, bits: meta.bitsStored, components: 1, signed: !!meta.signed, samples }, c.display, c.width, c.height, 1);
  const lvp = fs.readFileSync(`${S}/lvp/out/${i}.rgba`), app = fs.readFileSync(c.app);
  console.log(c.from, c.width, "lavapipe vs ref", JSON.stringify(diff(lvp, ref)), "| app vs ref", JSON.stringify(diff(app, ref)), "| app vs lavapipe", JSON.stringify(diff(app, lvp)));
});
