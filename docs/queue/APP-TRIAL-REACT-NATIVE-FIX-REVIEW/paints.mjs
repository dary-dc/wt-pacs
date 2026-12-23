// Each kept .rgba against paintReference of its kept .samples (digest-checked apart), the display and side its rows hold.
import fs from "node:fs";
import crypto from "node:crypto";
const [repo, art, flip] = process.argv.slice(2);
const { paintReference } = await import(`${repo}/client/paint/reference.js`);
const meta = JSON.parse(fs.readFileSync(`${art}/demo/dbts_a1.metadata.json`));
const steps = { first: 0, jump: 28, scroll: 38 };
for (const sys of ["android", "ios"]) for (const v of fs.readdirSync(`${art}/${sys}`).filter((d) => /^\d-/.test(d))) {
  const rows = JSON.parse(fs.readFileSync(`${art}/${sys}/${v}/${v.split("-")[1]}.json`));
  for (const [name, i] of Object.entries(steps)) {
    const b = fs.readFileSync(`${art}/${sys}/${v}/${name}.samples`);
    const samples = new Uint16Array(b.buffer, b.byteOffset, b.byteLength / 2);
    const display = rows.paints.find((p) => p.i === i && p.display).display;
    const ref = paintReference({ width: meta.width, height: meta.height, bits: meta.bitsStored, components: 1, signed: false, samples }, display, rows.side, rows.side, 1);
    const got = fs.readFileSync(`${art}/${sys}/${v}/${name}.rgba`);
    if (flip === name && v === "1-plain" && sys === "android") got[12345] ^= 1;
    let diff = 0;
    for (let k = 0; k < got.length; k++) diff += got[k] !== ref[k];
    console.log(sys, v, name, i, `side ${rows.side}`, `bytes ${got.length}/${ref.length}`, `differ ${diff}`, crypto.createHash("sha1").update(got).digest("hex").slice(0, 12));
  }
}
