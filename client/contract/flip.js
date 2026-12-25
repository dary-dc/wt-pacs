// The package decoder for dispatch-rig.ts, one sample flipped in what it decodes: in the first decoder object
// only, the one reused, or with `every` in each, a second decode's too. Reached through flip-glue-first.js and flip-glue-all.js.
export async function flipped(opts, every) {
  const dir = "/client/decode/wasm/vendor/openjph";
  const src = await (await fetch(`${dir}/openjphjs.js`)).text();
  const factory = new Function(`${src}\nreturn typeof Module !== "undefined" ? Module : OpenJPHModule;`).call(self);
  const M = await factory(opts);
  const Real = M.HTJ2KDecoder;
  let made = 0;
  M.HTJ2KDecoder = function HTJ2KDecoder() {
    const d = new Real();
    if (made++ > 0 && !every) return d;
    const decoded = d.getDecodedBuffer.bind(d);
    d.getDecodedBuffer = () => {
      const out = decoded();
      out[0] ^= 1;
      return out;
    };
    return d;
  };
  return M;
}
