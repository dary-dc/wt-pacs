// The visit of docs/app/evidence/worker-port-wait-ios.md §Protocol; `?join=port|page|nested&order=idle,scrolled`.
const query = new URLSearchParams(location.search);
const join = query.get("join");
const order = query.get("order").split(",");
const TURNS = 500;
const BLOCKS = 10;
// The viewer's measured hold while scrolling, about 0.08 of the main thread: viewer-scroll-hold.md §Results.
const HOLD_MS = 1.3;
const TICK_MS = 16;
const status = (s) => (document.getElementById("status").textContent = s);

const sender = new Worker(new URL("sender.js", import.meta.url));
const receiver = join === "nested" ? null : new Worker(new URL("receiver.js", import.meta.url));
const reports = [];
let reported = null;
const onReport = (e) => {
  if (e.data.kind !== "report") return false;
  reports.push(e.data);
  reported?.();
  return true;
};

if (join === "port") {
  const { port1, port2 } = new MessageChannel();
  sender.postMessage({ kind: "join", port: port1 }, [port1]);
  receiver.postMessage({ kind: "join", port: port2 }, [port2]);
} else if (join === "page") {
  sender.postMessage({ kind: "join" });
  receiver.postMessage({ kind: "join" });
  sender.onmessage = (e) => onReport(e) || receiver.postMessage(e.data, e.data.bytes ? [e.data.bytes] : []);
  receiver.onmessage = (e) => sender.postMessage(e.data);
} else {
  sender.postMessage({ kind: "join", nested: true });
}
if (join !== "page") sender.onmessage = onReport;

function scrolling() {
  let down = true;
  const timer = setInterval(() => {
    if (scrollY > 30000) down = false;
    if (scrollY < 100) down = true;
    scrollBy(0, down ? 40 : -40);
    dispatchEvent(new WheelEvent("wheel", { deltaY: down ? 40 : -40 }));
    const end = performance.now() + HOLD_MS;
    while (performance.now() < end);
  }, TICK_MS);
  return () => clearInterval(timer);
}

async function phase(name) {
  const done = new Promise((r) => (reported = r));
  const stop = name === "scrolled" ? scrolling() : () => {};
  const t0 = performance.now();
  sender.postMessage({ kind: "send", phase: name, turns: TURNS, blocks: BLOCKS });
  await done;
  stop();
  return { name, ms: Math.round(performance.now() - t0), ...reports.at(-1) };
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  await sleep(1000);
  const phases = [await phase("warm")];
  for (const name of order) {
    await sleep(1000);
    phases.push(await phase(name));
  }
  status("done");
  globalThis.__viewerResult = { join, order, turns: TURNS, blocks: BLOCKS, holdMs: HOLD_MS, phases, isolated: crossOriginIsolated };
})();
