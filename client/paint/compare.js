/**
 * A painted canvas against the reference, both RGBA rows top-down: the largest |Δ| and how many samples differ, and,
 * for an `edge` cell (its frame bright to the border, so black means outside), the pixels the two cover differently,
 * counted apart and left out of |Δ|.
 */
export function compare(ref, pixels, edge) {
  let worst = 0;
  let differ = 0;
  let coverage = 0;
  const black = (p, i) => p[i] === 0 && p[i + 1] === 0 && p[i + 2] === 0;
  for (let i = 0; i < ref.length; i += 4) {
    if (edge && black(ref, i) !== black(pixels, i)) {
      coverage++;
      continue;
    }
    for (let c = i; c < i + 4; c++) {
      const d = Math.abs(ref[c] - pixels[c]);
      if (d) differ++;
      if (d > worst) worst = d;
    }
  }
  return { worst, differ, coverage, samples: ref.length };
}
