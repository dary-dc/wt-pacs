// Review probe: the same decoded frame uploaded by texImage2D (a kept texture object) and by texSubImage2D (a texStorage2D
// texture a size), order alternating by frame, each timed to a 1-pixel readPixels. Software decode only.
import { codecString, sequence } from "/client/decode/av1-payload.js";

const ROUNDS = Number(new URLSearchParams(location.search).get("rounds") ?? 4);
const gl = new OffscreenCanvas(1, 1).getContext("webgl2");
gl.getExtension("EXT_color_buffer_float");
const pixel = new Float32Array(4);
const fb = gl.createFramebuffer();
const imageTex = gl.createTexture();
const stored = new Map();

function timed(fn, tex) {
  const t = performance.now();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  fn();
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.FLOAT, pixel);
  const ms = performance.now() - t, error = gl.getError();
  return { ms, error, value: pixel[0] };
}
const ways = {
  image: (f) => timed(() => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, f), imageTex),
  sub: (f) => {
    const key = `${f.displayWidth}x${f.displayHeight}`;
    if (!stored.has(key)) {
      const t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, f.displayWidth, f.displayHeight);
      stored.set(key, t);
    }
    return timed(() => gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.HALF_FLOAT, f), stored.get(key));
  },
};

async function frames(u) {
  const out = [];
  const vd = new VideoDecoder({ output: (f) => out.push(f), error: (e) => out.push(e) });
  vd.configure({ codec: u.codec, codedWidth: u.width, codedHeight: u.height, hardwareAcceleration: "prefer-software" });
  vd.decode(new EncodedVideoChunk({ type: "key", timestamp: 0, data: u.data }));
  await vd.flush();
  vd.close();
  return out[0];
}

const file = await (await fetch("/lab/devices/hw-cost-units.json")).json();
const units = file.units.filter((u) => u.frame === 0).map((u) => {
  const data = Uint8Array.from(atob(u.unit), (c) => c.charCodeAt(0));
  return { ...u, data, codec: codecString(sequence(data)) };
});
const rows = [];
for (const u of units) { const f = await frames(u); ways.image(f); ways.sub(f); f.close(); } // warm both, untimed
for (let round = 0; round < ROUNDS; round++) {
  for (const u of units) {
    for (let k = 0; k < 4; k++) {
      const f = await frames(u);
      const order = (round + k) % 2 ? ["sub", "image"] : ["image", "sub"];
      for (const way of order) rows.push({ round, width: u.width, height: u.height, k, way, first: way === order[0], format: f.format, ...ways[way](f) });
      f.close();
    }
  }
}
window.rows = rows;
document.body.dataset.done = "1";
