// The page's heights at each size it sends its view, injected by the lab's visits only:
// docs/app/evidence/page-whole-iphone.md §Two heights.
(() => {
  const notes = (globalThis.__heights = []);
  let probe;
  const insets = () => {
    if (!probe) {
      probe = document.createElement("div");
      probe.style.cssText = "position: fixed; visibility: hidden; padding: env(safe-area-inset-top) 0 env(safe-area-inset-bottom)";
      document.documentElement.append(probe);
    }
    const style = getComputedStyle(probe);
    return `${parseFloat(style.paddingTop)}+${parseFloat(style.paddingBottom)}`;
  };
  const canvas = () => document.getElementById("view");
  const note = (what, more = {}) => {
    if (notes.length >= 60) return;
    const c = canvas();
    notes.push({ what, ms: Math.round(performance.now()), innerHeight, visual: visualViewport?.height ?? null, insets: insets(),
      canvas: c ? `${c.clientWidth}x${c.clientHeight}` : null, ...more });
  };
  const post = Worker.prototype.postMessage;
  Worker.prototype.postMessage = function (message, ...transfer) {
    if (message?.size) note(message.kind, { size: `${message.size.width}x${message.size.height}@${message.size.dpr}` });
    return post.call(this, message, ...transfer);
  };
  addEventListener("resize", () => note("resize"));
  addEventListener("DOMContentLoaded", () => {
    note("loaded");
    if (canvas()) new ResizeObserver(() => note("canvas box")).observe(canvas());
    const t0 = performance.now();
    const painted = () => {
      if (/^1 \/ \d+$/.test(document.getElementById("number")?.textContent ?? "")) note("first paint");
      else if (performance.now() - t0 < 120000) requestAnimationFrame(painted);
    };
    painted();
  });
})();
