onmessage = (e) => {
  const gl = e.data.getContext("webgl2");
  if (!gl) return postMessage("no webgl2");
  gl.clearColor(0.5, 0.5, 0.5, 1);
  gl.clear(gl.COLOR_BUFFER_BIT);
  postMessage("ok");
};
