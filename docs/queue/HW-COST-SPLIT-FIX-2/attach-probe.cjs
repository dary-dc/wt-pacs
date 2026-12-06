const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage();
  await p.goto('about:blank');
  const r = await p.evaluate(() => {
    const w = 256, h = 256;
    const mk = () => { const y = new Uint16Array(w*h + 2*(w/2)*(h/2)).fill(512);
      return new VideoFrame(y, { format: "I420P10", codedWidth: w, codedHeight: h, timestamp: 0 }); };
    const gl = new OffscreenCanvas(1,1).getContext("webgl2");
    const ext = !!gl.getExtension("EXT_color_buffer_float");
    const px = new Float32Array(4); const out = { ext };
    for (const order of ["before", "after"]) {
      const tex = gl.createTexture(), fb = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      if (order === "before") gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
      const res = [];
      for (let i = 0; i < 3; i++) {
        const f = mk(); gl.bindTexture(gl.TEXTURE_2D, tex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT, f); f.close();
        const e1 = gl.getError();
        gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
        if (order === "after") gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
        const st = gl.checkFramebufferStatus(gl.FRAMEBUFFER).toString(16);
        gl.readPixels(0,0,1,1,gl.RGBA,gl.FLOAT,px);
        res.push({ e1, st, e2: gl.getError(), px: Array.from(px) });
      }
      out[order] = res;
    }
    return out;
  });
  console.log(JSON.stringify(r, null, 1)); await b.close();
})();
