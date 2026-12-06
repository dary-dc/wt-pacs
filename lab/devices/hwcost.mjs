// The hardware cost probe's order and arithmetic, apart from the browser so a test can hold them: docs/decode/hardware.md §22
export const ARMS = ["prefer-hardware", "prefer-software"];
// Each decoded frame is used once, by one of these, so every use pays what a first use pays.
export const USES = ["native", "rgba", "draw"];
export const PARTS = ["output", ...USES];
export const DECODES_A_RUN = 6;

/**
 * Every run in order: each round visits every size, rotated by the round, and decodes it A B B A with a fresh
 * decoder a run; A is hardware in even rounds and software in odd ones, so neither arm always goes first.
 */
export function schedule(rounds, sizes, arms = ARMS) {
  const runs = [];
  for (let round = 0; round < rounds; round++) {
    const [a, b] = round % 2 ? [arms[1], arms[0]] : arms;
    for (let i = 0; i < sizes; i++) {
      const size = (i + round) % sizes;
      for (const arm of b === undefined ? [a, a] : [a, b, b, a]) runs.push({ round, size, arm });
    }
  }
  return runs;
}

/** Decode k of a run: which of the two frames, and which use follows its output. */
export const decodeOf = (k) => ({ frame: k % 2, use: USES[k % USES.length] });

/** Least squares of ms on megapixels: ms = a + b · megapixels, and how much of the spread the line explains. */
export function fit(points) {
  const n = points.length;
  if (n < 2) return null;
  const xs = points.map((p) => p.pixels / 1e6), ys = points.map((p) => p.ms);
  const mx = xs.reduce((s, x) => s + x, 0) / n, my = ys.reduce((s, y) => s + y, 0) / n;
  let sxx = 0, sxy = 0, syy = 0;
  for (let i = 0; i < n; i++) {
    sxx += (xs[i] - mx) ** 2;
    sxy += (xs[i] - mx) * (ys[i] - my);
    syy += (ys[i] - my) ** 2;
  }
  if (!sxx) return null;
  const b = sxy / sxx, a = my - b * mx;
  return { a, b, r2: syy ? (sxy * sxy) / (sxx * syy) : 1, n };
}

export function quantile(sorted, q) {
  const at = (sorted.length - 1) * q, lo = Math.floor(at);
  return sorted[lo] + (sorted[Math.min(lo + 1, sorted.length - 1)] - sorted[lo]) * (at - lo);
}

const spread = (ms) => {
  const s = [...ms].sort((x, y) => x - y);
  return { median: quantile(s, 0.5), q1: quantile(s, 0.25), q3: quantile(s, 0.75), n: s.length };
};

/** A part's time of one decode row, or undefined where the row has none (an error, or another use). */
const partOf = (r, part) => (part === "output" ? r.output : r.use === part ? r.useMs : undefined);

/** Each size's spread, and the line through the sizes' medians, of { width, height, bytes, ms } points. */
function sized(points) {
  const sizes = new Map();
  for (const p of points) {
    const key = `${p.width}x${p.height}`;
    if (!sizes.has(key)) sizes.set(key, { pixels: p.width * p.height, bytes: [], ms: [] });
    sizes.get(key).ms.push(p.ms);
    sizes.get(key).bytes.push(p.bytes);
  }
  const bySize = [...sizes].map(([size, v]) => ({ size, pixels: v.pixels, bytes: spread(v.bytes).median, ...spread(v.ms) }))
    .sort((x, y) => x.pixels - y.pixels);
  return { bySize, fit: fit(bySize.map((s) => ({ pixels: s.pixels, ms: s.median }))) };
}

/** The lowest and highest a and b of the rounds' own lines: the interval a prediction is read against (hardware.md §22.3). */
export function interval(points) {
  const fits = [...new Set(points.map((p) => p.round))].map((r) => sized(points.filter((p) => p.round === r)).fit).filter(Boolean);
  if (fits.length < 2) return null;
  const range = (xs) => [Math.min(...xs), Math.max(...xs)];
  return { a: range(fits.map((f) => f.a)), b: range(fits.map((f) => f.b)), rounds: fits.length };
}

/**
 * Per arm and part: each size's spread, the line through the sizes' medians and its interval over rounds. `first`
 * decodes are a decoder's start, not a frame's, and are summarized apart.
 */
export function summarize(rows) {
  const out = {};
  for (const arm of new Set(rows.map((r) => r.arm))) {
    out[arm] = {};
    const mine = rows.filter((r) => r.arm === arm);
    for (const part of ["first", ...PARTS]) {
      const points = mine.map((r) => ({ ...r, ms: part === "first" ? (r.first ? r.output : undefined) : r.first ? undefined : partOf(r, part) }))
        .filter((p) => typeof p.ms === "number");
      out[arm][part] = { ...sized(points), interval: interval(points) };
    }
  }
  return out;
}

/** Per arm, how many decodes came out in each pixel format: the per-run check of which decoder ran (hardware.md §22.3). */
export function formats(rows) {
  const out = {};
  for (const r of rows) {
    if (!r.format) continue;
    out[r.arm] ??= {};
    out[r.arm][r.format] = (out[r.arm][r.format] ?? 0) + 1;
  }
  return out;
}

/** Per size and part, hardware minus software within each round (each arm's two runs' medians averaged), over the rounds. */
export function paired(rows, [hw, sw] = ARMS) {
  const cell = new Map();
  for (const r of rows) {
    if (r.first) continue;
    for (const part of PARTS) {
      const ms = partOf(r, part);
      if (typeof ms !== "number") continue;
      const key = `${r.width}x${r.height}|${part}|${r.round}`;
      if (!cell.has(key)) cell.set(key, { [hw]: new Map(), [sw]: new Map() });
      const runs = cell.get(key)[r.arm];
      if (!runs) continue;
      if (!runs.has(r.run)) runs.set(r.run, []);
      runs.get(r.run).push(ms);
    }
  }
  const mean = (runs) => [...runs.values()].reduce((s, ms) => s + spread(ms).median, 0) / runs.size;
  const diffs = new Map();
  for (const [key, arms] of cell) {
    if (!arms[hw].size || !arms[sw].size) continue;
    const [size, part] = key.split("|");
    const k = `${size}|${part}`;
    if (!diffs.has(k)) diffs.set(k, []);
    diffs.get(k).push(mean(arms[hw]) - mean(arms[sw]));
  }
  return [...diffs].map(([k, d]) => { const [size, part] = k.split("|"); return { size, part, ...spread(d) }; });
}
