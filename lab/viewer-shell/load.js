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
  // `channel` posts on a MessageChannel, `window` to the window itself: WebKit may carry a port's messages through
  // another process (docs/app/evidence/viewer-scroll-hold.md §Theory).
  function watch(ms, probe) {
    return new Promise((resolve) => {
      const turns = [];
      const frames = [];
      const end = performance.now() + ms;
      const onFrame = (t) => { frames.push(t); if (t < end) requestAnimationFrame(onFrame); };
      requestAnimationFrame(onFrame);
      const key = `load-${Math.random()}`;
      const { port1, port2 } = probe === "window" ? {} : new MessageChannel();
      const post = probe === "window" ? () => postMessage(key, "*") : () => port2.postMessage(0);
      const turn = (e) => {
        if (probe === "window" && e.data !== key) return;
        const t = performance.now();
        turns.push(t);
        if (t < end) return post();
        removeEventListener("message", turn);
        resolve({ turns, frames });
      };
      if (probe === "window") addEventListener("message", turn);
      else port1.onmessage = turn;
      post();
    });
  }

  // paints.js's stamps on this page's clock, or null on a page whose view worker does not load it.
  function paints() {
    const channel = new BroadcastChannel("paints");
    return new Promise((resolve) => {
      const done = (stamps) => (channel.close(), resolve(stamps));
      channel.onmessage = ({ data }) => done(data.map((t) => round(t - performance.timeOrigin)));
      setTimeout(() => done(null), 1000);
      channel.postMessage("ask");
    });
  }

  const gaps = (times) => times.slice(1).map((t, i) => t - times[i]);
  const round = (ms) => Math.round(ms * 100) / 100;
  // Every turn's count, and each gap over LONG_MS kept whole: the turns between are the loop's own, a few µs each.
  const LONG_MS = 4;
  // Before each phase, so the last one's asks and paints have landed.
  const SETTLE_MS = 4000;

  async function phase(name, act, ms, probe) {
    const shown = new Set();
    let step = 0;
    const before = status();
    globalThis.pageCallbacks?.splice(0);
    const timer = act && setInterval(() => { act(step++); shown.add(number()); }, 16);
    const { turns, frames } = await watch(ms, probe);
    if (timer) clearInterval(timer);
    const drawn = (await paints())?.filter((t) => t >= turns[0] && t <= turns.at(-1)) ?? null;
    const long = gaps(turns).flatMap((g, i) => (g > LONG_MS ? [i] : []));
    // callbacks.js's, when the page loads it: [start, length, kind] on the turns' clock, as longStarts.
    const callbacks = globalThis.pageCallbacks?.splice(0).map(([t, length, kind]) => [round(t), round(length), kind]) ?? null;
    return { name, probe, ms, before, after: status(), acts: step, shown: shown.size, turns: turns.length, span: round(turns.at(-1) - turns[0]),
      longGaps: long.map((i) => round(turns[i + 1] - turns[i])), longStarts: long.map((i) => round(turns[i])), frameGaps: gaps(frames).map(round), frames: frames.map(round), paints: drawn, callbacks };
  }

  globalThis.shellLoad = async (order, probe = "channel") => {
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
      phases.push(await phase(name, acts[name], 5000, probe));
    }
    return { painted: true, n, firstMs, phases, status: status() };
  };
})();
