/** `?strip=1`: the window live, a line of a cell a frame between the picture and the bar, its four counts in the bar. client/README.md §The viewer, *`?strip=1`* */

/** By the controller's state, 0 not asked … 3 decoded: the words, the colour, and the cell's height, so the states differ without colour too. */
export const STATES = [
  { word: "not asked for", short: "not asked", colour: "#5a5a5a", height: 0.25 },
  { word: "on the way", short: "coming", colour: "#ffb000", height: 0.5 },
  { word: "on this device", short: "cache", colour: "#3d8bff", height: 0.75 },
  { word: "ready to show", short: "memory", colour: "#2fd35a", height: 1 },
];

/** The fewest device pixels a cell takes: past `width / MIN_CELL` frames, frames are grouped. */
const MIN_CELL = 2;

/** `states` in `columns` cells, frames split evenly; a cell's state is the one most of its frames are in, at a tie the less ready. */
export function cellsOf(states, columns) {
  const n = states.length;
  const k = Math.max(1, Math.min(n, columns));
  return Array.from({ length: k }, (_, c) => {
    const count = [0, 0, 0, 0];
    for (let i = Math.floor((c * n) / k); i < Math.floor(((c + 1) * n) / k); i++) count[states[i]] += 1;
    return count.indexOf(Math.max(...count));
  });
}

/** The four counts: frames in each state, ready first, of the series. */
export function countsOf(states) {
  const count = [0, 0, 0, 0];
  for (const s of states) count[s] += 1;
  return [3, 2, 1, 0].map((s) => ({ ...STATES[s], frames: count[s] }));
}

/** The counts in full words, as a pointer over the line or the counts shows them. */
export const sentenceOf = (states) => [...countsOf(states).map(({ frames, word }) => `${frames} ${word}`), `of ${states.length}`].join(" · ");

function draw(canvas, { states, current }) {
  const dpr = self.devicePixelRatio || 1;
  const width = Math.round(canvas.clientWidth * dpr);
  const height = Math.round(canvas.clientHeight * dpr);
  if (canvas.width !== width || canvas.height !== height) [canvas.width, canvas.height] = [width, height];
  const g = canvas.getContext("2d");
  g.clearRect(0, 0, width, height);
  const cells = cellsOf(states, Math.floor(width / MIN_CELL));
  const w = width / cells.length;
  const gap = w >= 4 * dpr ? dpr : 0;
  cells.forEach((s, c) => {
    const h = Math.max(1, Math.round(height * STATES[s].height));
    g.fillStyle = STATES[s].colour;
    g.fillRect(Math.round(c * w), height - h, Math.max(1, Math.round((c + 1) * w) - Math.round(c * w) - gap), h);
  });
  const x = Math.round(((current + 0.5) * width) / states.length);
  g.fillStyle = "#000";
  g.fillRect(x - 2 * dpr, 0, 4 * dpr, height);
  g.fillStyle = "#fff";
  g.fillRect(x - dpr, 0, 2 * dpr, height);
}

function write(counts, states, full) {
  const spans = countsOf(states).map(({ word, short, colour, frames }) => {
    const span = document.createElement("span");
    span.style.setProperty("--swatch", colour);
    span.textContent = `${frames} ${full ? word : short}`;
    return span;
  });
  counts.replaceChildren(...spans.flatMap((span, k) => (k ? [" ", span] : [span])));
}

const same = (a, b) => a && a.current === b.current && a.states.length === b.states.length && a.states.every((s, i) => s === b.states[i]);

/** Asks `view` for the strip once a displayed frame, the next ask after the last answer, and redraws only what changed; a tap on the line or the counts unfolds `bar` and spells them out. */
export function runStrip(line, counts, bar, view) {
  line.hidden = counts.hidden = false;
  let last = null;
  let size = "";
  const render = () => {
    const sentence = sentenceOf(last.states);
    line.title = counts.title = sentence;
    write(counts, last.states, bar.classList.contains("unfolded"));
  };
  line.onclick = counts.onclick = () => {
    bar.classList.toggle("unfolded");
    if (last) render();
  };
  // However the bar unfolds (here, or a tap on the status line), the counts follow; off a touch screen the line stays above it.
  const followsBar = !document.body.classList.contains("tap");
  new ResizeObserver(() => {
    if (followsBar) line.style.bottom = bar.classList.contains("unfolded") ? `calc(${bar.getBoundingClientRect().height}px + var(--bottom))` : "";
    if (last) render();
  }).observe(bar);
  const tick = async () => {
    try {
      const s = await view.strip();
      const now = `${line.clientWidth}×${line.clientHeight}×${self.devicePixelRatio}`;
      if (!same(last, s) || now !== size) {
        draw(line, s);
        [last, size] = [s, now];
        render();
      }
      requestAnimationFrame(tick);
    } catch (e) {
      counts.textContent = `strip: ${e?.message ?? e}`;
      setTimeout(() => requestAnimationFrame(tick), 1000);
    }
  };
  requestAnimationFrame(tick);
}
