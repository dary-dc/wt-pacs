// The return visit's steps on the product's page, run by the shell: docs/native/evidence/viewer-in-app-shell.md §Protocol.
// Reads only what a reader sees: `#number` reads "k / n" once frame k is painted, "k / n · …" before.
(() => {
  const number = () => document.getElementById("number").textContent;
  const status = () => document.getElementById("status").textContent;
  const total = () => Number(/^\d+ \/ (\d+)/.exec(number())?.[1] ?? NaN);
  const painted = (k) => number() === `${k} / ${total()}`;
  const received = () => Number(/received (\d+)/.exec(status())?.[1] ?? NaN);

  async function until(done, ms) {
    const t0 = performance.now();
    while (!done()) {
      if (performance.now() - t0 > ms) return null;
      await new Promise((r) => setTimeout(r, 50));
    }
    return Math.round(performance.now() - t0);
  }

  /** `k` is 1-based, as the page shows it. */
  async function step(name, act, k) {
    const before = received();
    act();
    const ms = await until(() => painted(k), 20000);
    return { name, frame: k, painted: ms !== null, ms, number: number(), receivedBefore: before, receivedAfter: received() };
  }

  const slider = (i) => {
    const el = document.getElementById("slice");
    el.value = String(i);
    el.dispatchEvent(new Event("input"));
  };
  const wheel = (deltaY) => document.getElementById("view").dispatchEvent(new WheelEvent("wheel", { deltaY, cancelable: true, bubbles: true }));

  globalThis.shellDrive = {
    async before() {
      const firstMs = await until(() => painted(1), 120000);
      const n = total();
      if (firstMs === null) return { first: { painted: false, number: number() }, status: status() };
      const jump = await step("jump", () => slider(n - 1), n);
      const scroll = [];
      for (let k = 1; k <= 5; k++) scroll.push(await step("scroll", () => wheel(-100), n - k));
      return { n, first: { painted: true, ms: firstMs }, jump, scroll, status: status() };
    },
    /** The change visit's: the first frame, then each slice the shell asks around a switch. */
    async first() {
      const ms = await until(() => painted(1), 120000);
      return { n: total(), first: { painted: ms !== null, ms }, status: status() };
    },
    async ask(k) {
      return { asked: await step("ask", () => slider(k - 1), k), status: status() };
    },
    async after() {
      const n = total();
      const k = Math.floor(n / 2);
      return { asked: await step("ask", () => slider(k - 1), k), status: status(), visibility: document.visibilityState };
    },
  };
})();
