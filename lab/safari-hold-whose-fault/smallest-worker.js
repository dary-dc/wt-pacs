const COLOURS = [[1, 0, 0], [0, 0.5, 0], [0, 0, 1], [1, 1, 0], [1, 0, 1], [0, 1, 1], [1, 0.5, 0], [0.5, 0, 1]];

let gl = null;
onmessage = ({ data }) => {
  if (data.canvas) {
    data.canvas.addEventListener("webglcontextlost", (e) => (e.preventDefault(), postMessage({ kind: "lost" })));
    data.canvas.addEventListener("webglcontextrestored", () => postMessage({ kind: "restored" }));
    gl = data.canvas.getContext("webgl2");
    return postMessage({ kind: "ready", webgl2: !!gl, workerAnimationFrame: typeof self.requestAnimationFrame === "function" });
  }
  gl.clearColor(...COLOURS[data.step], 1);
  gl.clear(gl.COLOR_BUFFER_BIT);
  postMessage({ kind: "cleared", step: data.step });
};
