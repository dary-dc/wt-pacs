// Grey 64 × 64 bitmaps made four ways and posted to the page: post-probe.html.
const grey = (kind) => {
  const c = new OffscreenCanvas(64, 64);
  if (kind === "2d") {
    const x = c.getContext("2d");
    x.fillStyle = "rgb(128, 128, 128)";
    x.fillRect(0, 0, 64, 64);
  } else {
    const gl = c.getContext("webgl2", { alpha: false, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: false });
    gl.clearColor(0.5, 0.5, 0.5, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
  }
  return c;
};
const send = (name, bitmap, transfer) => postMessage({ case: name, inWorker: bitmap ? [bitmap.width, bitmap.height] : null, bitmap }, transfer && bitmap ? [bitmap] : []);
for (const kind of ["webgl2", "2d"]) {
  send(`${kind} transferToImageBitmap, transferred`, grey(kind).transferToImageBitmap(), true);
  send(`${kind} transferToImageBitmap, cloned`, grey(kind).transferToImageBitmap(), false);
  send(`${kind} createImageBitmap, transferred`, await createImageBitmap(grey(kind)), true);
}
postMessage({ done: true });
