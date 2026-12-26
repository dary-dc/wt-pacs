// First import of the run's copy of the view worker: stamps each paint that reaches the canvas, a draw to the default
// framebuffer, the only kind that commits the picture; under STILL none is drawn. docs/app/evidence/viewer-scroll-frames.md
const STILL = false;
const stamps = [];
const gl = WebGL2RenderingContext.prototype;
const { bindFramebuffer, clear, drawArrays } = gl;
let onCanvas = true;
gl.bindFramebuffer = function (target, framebuffer) {
  if (target !== this.READ_FRAMEBUFFER) onCanvas = framebuffer === null;
  return bindFramebuffer.call(this, target, framebuffer);
};
gl.clear = function (mask) {
  if (!(STILL && onCanvas)) clear.call(this, mask);
};
gl.drawArrays = function (...args) {
  if (onCanvas) stamps.push(performance.timeOrigin + performance.now());
  if (!(STILL && onCanvas)) drawArrays.apply(this, args);
};
// Epoch ms, answered and cleared on each ask of load.js, which asks only after a phase's watch.
const channel = new BroadcastChannel("paints");
channel.onmessage = () => channel.postMessage(stamps.splice(0));
