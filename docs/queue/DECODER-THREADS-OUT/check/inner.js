self.onmessage = async ({ data: { kind, d } }) => {
  try {
    if (kind === "av1") {
      const m = await import("/client/decode/av1-dav1d.js");
      await m.init(d);
      const bytes = new Uint8Array(await (await fetch("/client/contract/av1/g8.av1")).arrayBuffer());
      let pic;
      try { const p = m.picture(bytes); pic = `${p.width}x${p.height} ${p.bits}b`; } catch (err) { pic = `picture: ${err.message}`; }
      self.postMessage({ ok: true, pic });
    } else {
      const m = await import("/client/decode/htj2k.js");
      await m.init(d);
      const b = new Uint8Array(await (await fetch("/client/contract/frames/grey-16.j2c")).arrayBuffer());
      const a = m.decodeFrame(b.slice(), undefined, false), f = m.decodeFrame(b.slice(), undefined, true);
      const x = new Uint8Array(a.pixels), y = new Uint8Array(f.pixels);
      self.postMessage({ ok: true, size: `${a.info.width}x${a.info.height}`, reused0: x[0], fresh0: y[0] });
    }
  } catch (err) { self.postMessage({ ok: false, error: String(err.message ?? err) }); }
};
