/** What the page writes of a shown frame: its mark, the overlay's line and the status line's error. client/README.md §The page */

export function withExtras(href, q) {
  const on = ["strip", "telemetry", "overlay"].filter((k) => q.get(k) === "1").map((k) => `${k}=1`).join("&");
  return on ? `${href}${href.includes("?") ? "&" : "?"}${on}` : href;
}

/** The mark beside a frame `s` as the controller's `shown` or `withheld` event gives it, `{ className, text }`; a labelled frame unchecked has none, a failed check is never shown. */
export const markOf = (s) =>
  s.level ? { className: "level", text: `resolution preview · level ${s.level}` }
  : s.exact === true || (s.quality && s.exact !== false) ? { className: "", text: "" }
  : s.exact === false ? { className: "inexact", text: `NOT EXACT — ${s.reason ?? ""}, not shown` }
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

/** The error the status line ends with, of `errors` as the page collected them, while `shown` is painted: not a lossless check its frame has since passed,
 *  nor a lost ask whose frame was shown after it (`shownAt`: a frame's index → `errors.length` when last shown). */
export const lastError = (errors, shown, shownAt = new Map()) =>
  errors.findLast((e, k) => !(shown?.quality === "lossless" && e.startsWith(`frame ${shown.i}: lossless: `)) && !(k < shownAt.get(askedAgain(e))));
const askedAgain = (e) => Number(/^frame (\d+): (?!lossless: ).*; asked again$/.exec(e)?.[1]);

const VIEW = "AV1 view";
const LABELS = {
  optimal: VIEW,
  asking: `${VIEW} · fetching lossless…`,
  lossless: "✓ Lossless",
  failed: `Lossless check failed · ${VIEW} shown`,
  waiting: "Not ready · lossless asked again when connected",
};
/** The quality label of what is painted, `{ className, text }`: the class gives its colour, the text says the same. */
export const labelOf = (quality) => ({ className: quality ?? "", text: LABELS[quality] ?? "" });

/** The lossless button is shown only where a press asks something: on the view, and on a failed check. */
export const losslessAskable = (quality) => quality === "optimal" || quality === "failed";

/** A tap on the label or the status line unfolds the status bar to its whole line, wrapped; the next folds it. */
export const unfoldOnTap = (bar, e) => e.pointerType === "touch" && bar.classList.toggle("unfolded");

/** A touch screen's controls, `panel`: `toggle()` (a tap on the picture) shows or hides it; shown, it goes `ms` after it came or was last touched, folded. */
export function panelOn(panel, ms = 5000, { later = setTimeout, cancel = clearTimeout } = {}) {
  let timer = null;
  const set = (shown) => {
    cancel(timer);
    panel.classList.toggle("shown", shown);
    if (!shown) panel.classList.remove("unfolded");
    timer = shown ? later(() => set(false), ms) : null;
  };
  panel.addEventListener("pointerdown", () => panel.classList.contains("shown") && set(true));
  return () => set(!panel.classList.contains("shown"));
}

/** The slice's number over the picture, `48 / 96`, marked ` · …` while the slice under the hand, `current`, is not the one painted, `shown`. */
export const numberOf = (current, n, shown) => `${current + 1} / ${n}${shown?.i === current ? "" : " · …"}`;

/** The telemetry panel's text from a poll of `view.telemetry()` and the one before it: bandwidth is the frames' coded bytes in between the two. */
export function telemetryText(m, before) {
  const ms = (x) => (x === null || x === undefined ? "–" : `${Math.round(x)} ms`);
  const bytes = (p) => p?.arrivals?.bytes;
  const mbits = bytes(m) !== undefined && bytes(before) !== undefined && m.at > before.at ? (8 * (bytes(m) - bytes(before))) / ((m.at - before.at) * 1000) : null;
  const link = m.link ?? {};
  const decodes = Object.entries(m.decodeMs).filter(([, x]) => x !== null).map(([kind, x]) => `${kind} ${ms(x)}`);
  return [
    `window: ${m.decodedAhead} ahead, ${m.decodedBehind} behind`,
    `mean download ${ms(m.wireMs)} · decode${decodes.length ? `: ${decodes.join(", ")}` : " –"} · paint ${ms(m.paintMs)}`,
    [`network: ${mbits === null ? "–" : mbits === 0 ? "idle" : `${mbits.toFixed(1)} Mbit/s`}`,
      ...(bytes(m) === undefined ? [] : [`${(bytes(m) / 1e6).toFixed(1)} MB received`]),
      ...(link.rttMs === undefined ? [] : [`round trip ${ms(link.rttMs)}`]),
      ...(link.packetsLost === undefined ? [] : [`lost ${link.packetsLost} of ${link.packetsSent} sent`])].join(" · "),
  ].join("\n");
}

export const cacheText = (m) => `cached ${m.cached.ahead + m.cached.decoded}; read from the cache ${m.fromCache}`;
