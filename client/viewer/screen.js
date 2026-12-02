/** What the page writes of a shown frame: its mark, the overlay's line and the status line's error. client/README.md §The page */

/** The mark beside a frame `s` as the controller's `shown` event gives it, `{ className, text }`; a labelled frame unchecked has none. */
export const markOf = (s) =>
  s.level ? { className: "level", text: `resolution preview · level ${s.level}` }
  : s.exact === true || (s.quality && s.exact !== false) ? { className: "", text: "" }
  : s.exact === false ? { className: "inexact", text: `NOT EXACT — ${s.reason ?? ""}` }
  : { className: "unchecked", text: "no digest" };

/** The overlay's line: the route, the wire bytes and the decode time of `about`, then, on its own frames, the optimal-quality series `lossy`'s parameters. */
export function overlayText(about, quality, lossy) {
  const kb = about.wireBytes === undefined ? "?" : (about.wireBytes / 1024).toFixed(1);
  const ms = about.decodeMs === undefined ? "?" : about.decodeMs.toFixed(1);
  const cut = lossy?.bitsStored ? ` depth cut of ${lossy.bitsStored}` : "";
  const series = lossy && quality !== "lossless" ? ` · Q ${lossy.q} · G ${lossy.g} · ${lossy.depth}-bit${cut}` : "";
  const route = about.refusal ? `${about.route} after WebCodecs refused: ${about.refusal}` : about.route ?? "?";
  return `${route} · ${kb} KB · decode ${ms} ms${series}`;
}

/** The error the status line ends with, of `errors` as the page collected them, while `shown` is painted: not a lossless check its frame has since passed. */
export const lastError = (errors, shown) =>
  errors.findLast((e) => !(shown?.quality === "lossless" && e.startsWith(`frame ${shown.i}: lossless: `)));

const VIEW = "AV1 view";
const LABELS = {
  optimal: VIEW,
  asking: `${VIEW} · fetching lossless…`,
  lossless: "✓ Lossless",
  failed: `Lossless check failed · ${VIEW} shown`,
};
/** The quality label of what is painted, `{ className, text }`: the class gives its colour, the text says the same. */
export const labelOf = (quality) => ({ className: quality ?? "", text: LABELS[quality] ?? "" });

/** The lossless button's word: what a press shows next, the view while the exact frame is asked or shown. */
export const buttonOf = (quality) => (quality === "lossless" || quality === "asking" ? VIEW : "lossless");

/** A tap on the label or the status line unfolds the status bar to its whole line, wrapped; the next folds it. */
export const unfoldOnTap = (bar, e) => e.pointerType === "touch" && bar.classList.toggle("unfolded");
