// The load visit: how long the product's page holds its main thread while a reader scrolls, by the gaps between the
// turns of a loop of posted messages. docs/app/evidence/leanest-link-on-the-iphone.md §Protocol
(() => {
  const number = () => document.getElementById("number").textContent;
  const status = () => document.getElementById("status").textContent;
  const painted = () => /^\d+ \/ \d+$/.test(number());
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const wheel = (deltaY) => document.getElementById("view").dispatchEvent(new WheelEvent("wheel", { deltaY, cancelable: true, bubbles: true }));
  const slider = (i) => {
    const el = document.getElementById("slice");
    el.value = String(i);
    el.dispatchEvent(new Event("input"));
  };

  // Every turn of the loop is one task; a gap between two turns is how long a task posted then would have waited.
  function watch(ms) {
    return new Promise((resolve) => {
      const { port1, port2 } = new MessageChannel();
      const turns = [];
      const frames = [];
      const end = performance.now() + ms;
      const onFrame = (t) => { frames.push(t); if (t < end) requestAnimationFrame(onFrame); };
      requestAnimationFrame(onFrame);
      port1.onmessage = () => {
        const t = performance.now();
        turns.push(t);
        if (t < end) port2.postMessage(0);
        else resolve({ turns, frames });
      };
      port2.postMessage(0);
    });
  }

  const gaps = (times) => times.slice(1).map((t, i) => t - times[i]);
  const round = (ms) => Math.round(ms * 100) / 100;
  // Every turn's count, and each gap over LONG_MS kept whole: the turns between are the loop's own, a few µs each.
  const LONG_MS = 4;
  // Before each phase, so the last one's asks and paints have landed.
  const SETTLE_MS = 4000;

  async function phase(name, act, ms) {
    const shown = new Set();
    let step = 0;
    const before = status();
    const timer = act && setInterval(() => { act(step++); shown.add(number()); }, 16);
    const { turns, frames } = await watch(ms);
    if (timer) clearInterval(timer);
    return { name, ms, before, after: status(), acts: step, shown: shown.size, turns: turns.length, span: round(turns.at(-1) - turns[0]),
      longGaps: gaps(turns).filter((g) => g > LONG_MS).map(round), frameGaps: gaps(frames).map(round) };
  }

  globalThis.shellLoad = async (order) => {
    const t0 = performance.now();
    while (!painted()) {
      if (performance.now() - t0 > 120000) return { painted: false, number: number(), status: status() };
      await sleep(50);
    }
    const firstMs = Math.round(performance.now() - t0);
    const n = Number(/\/ (\d+)/.exec(number())[1]);
    const acts = {
      idle: null,
      wheel: (k) => wheel(Math.floor(k / n) % 2 ? 100 : -100),
      slider: (k) => slider(Math.floor(k / n) % 2 ? n - 1 - (k % n) : k % n),
    };
    const phases = [];
    for (const name of order) {
      await sleep(SETTLE_MS);
      phases.push(await phase(name, acts[name], 5000));
    }
    return { painted: true, n, firstMs, phases, status: status() };
  };
})();
