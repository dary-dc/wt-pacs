/** `?strip=1`: the window live, a cell a frame along the picture's foot, and its four counts. client/README.md §The viewer, *`?strip=1`* */

/** By the controller's state, 0 not asked … 3 decoded: the word, the colour, and the cell's height, so the states differ without colour too. */
export const STATES = [
  { word: "not asked for", colour: "#5a5a5a", height: 0.2 },
  { word: "on the way", colour: "#ffb000", height: 0.45 },
  { word: "on this device", colour: "#3d8bff", height: 0.7 },
  { word: "ready to show", colour: "#2fd35a", height: 1 },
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
    const h = Math.max(dpr, Math.round(height * STATES[s].height));
    g.fillStyle = STATES[s].colour;
    g.fillRect(Math.round(c * w), height - h, Math.max(1, Math.round((c + 1) * w) - Math.round(c * w) - gap), h);
  });
  const x = Math.round(((current + 0.5) * width) / states.length);
  g.fillStyle = "#000";
  g.fillRect(x - 2 * dpr, 0, 4 * dpr, height);
  g.fillStyle = "#fff";
  g.fillRect(x - dpr, 0, 2 * dpr, height);
}

function write(output, states) {
  const spans = countsOf(states).map(({ word, colour, frames }) => {
    const span = document.createElement("span");
    span.style.setProperty("--swatch", colour);
    span.textContent = `${frames} ${word}`;
    return span;
  });
  output.replaceChildren(...spans.flatMap((span) => [span, " · "]), `of ${states.length}`);
}

const same = (a, b) => a && a.current === b.current && a.states.length === b.states.length && a.states.every((s, i) => s === b.states[i]);

/** Asks `view` for the strip once a displayed frame, the next ask after the last answer, and redraws only what changed. */
export function runStrip(el, view) {
  el.hidden = false;
  const canvas = el.querySelector("canvas");
  const output = el.querySelector("output");
  let last = null;
  let size = "";
  const tick = async () => {
    try {
      const s = await view.strip();
      const now = `${canvas.clientWidth}×${canvas.clientHeight}×${self.devicePixelRatio}`;
      if (!same(last, s) || now !== size) {
        draw(canvas, s);
        write(output, s.states);
        [last, size] = [s, now];
      }
      requestAnimationFrame(tick);
    } catch (e) {
      output.textContent = `strip: ${e?.message ?? e}`;
      setTimeout(() => requestAnimationFrame(tick), 1000);
    }
  };
  requestAnimationFrame(tick);
}
