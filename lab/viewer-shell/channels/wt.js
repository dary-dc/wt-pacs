// The WebTransport visit's page: our worker's own WebTransport asked N bytes, the page's main thread idle or held.
// docs/app/evidence/leanest-link-on-the-iphone.md §Protocol
const SIZES = { gesture: 11, frame: 1_210_937 };
const ROUNDS = 20;
const ASKS = 10;
const GAP_MS = 70;
let load = 'idle';

function hold() {
  if (load !== 'held') return;
  const end = performance.now() + 50;
  while (performance.now() < end);
  setTimeout(hold, 0);
}

function setLoad(next) {
  const was = load;
  load = next;
  if (next === 'held' && was !== 'held') setTimeout(hold, 0);
}

// Park–Miller, seeded: the cells' order in each round.
function shuffled(items, state) {
  const out = [...items];
  for (let i = out.length - 1; i > 0; i--) {
    state.s = (state.s * 16807) % 2147483647;
    const j = state.s % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

async function visit() {
  const worker = new Worker('wt-worker.js');
  const ask = (message) => new Promise((resolve) => {
    worker.onmessage = (e) => resolve(e.data);
    worker.postMessage(message);
  });
  const url = new URLSearchParams(location.search).get('wt');
  const opened = await ask({ open: url });
  const rows = [];
  if (opened.error) return { opened, rows };
  const state = { s: 20261225 };
  for (let round = 0; round < ROUNDS; round++) {
    const cells = shuffled(['idle', 'held'].flatMap((l) => Object.keys(SIZES).map((size) => [l, size])), state);
    for (const [l, size] of cells) {
      setLoad(l);
      await new Promise((r) => setTimeout(r, 100));
      const { asks } = await ask({ asks: ASKS, bytes: SIZES[size], gapMs: GAP_MS });
      setLoad('idle');
      rows.push({ round, load: l, size, asks });
    }
  }
  return { opened, rows };
}

visit().then(
  (result) => (globalThis.__wt = JSON.stringify({ ...result, userAgent: navigator.userAgent })),
  (err) => (globalThis.__wt = JSON.stringify({ error: String(err) })),
);
