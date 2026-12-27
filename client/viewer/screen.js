/** What the page writes of a shown frame: its mark, the overlay's line and the status line's error. client/README.md §The page */
import { browserOf } from "./telemetry.js";

export function withExtras(href, q) {
  const on = ["strip", "telemetry", "overlay"].filter((k) => q.get(k) === "1").map((k) => `${k}=1`).join("&");
  return on ? `${href}${href.includes("?") ? "&" : "?"}${on}` : href;
}

/** The mark beside a frame `s` as the controller's `shown` or `withheld` event gives it, `{ className, text }`; a labelled frame unchecked has none, a failed check is never shown; `withheldMark`, a slice withheld for good. */
export const markOf = (s) =>
  s.level ? { className: "level", text: `resolution preview · level ${s.level}` }
  : s.exact === true || (s.quality && s.exact !== false) ? { className: "", text: "" }
  : s.exact === false ? { className: "inexact", text: `NOT EXACT, not shown — ${s.reason ?? ""}` }
  : { className: "unchecked", text: "no digest" };

export const withheldMark = (w) => (w.exact === false ? markOf(w) : { className: "refused", text: `NOT SHOWN — ${w.reason}` });

/** The mark over a page that does not open, `why` its refusal: a series the host does not serve is named in a reader's words. */
export function refusalMark(why) {
  const absent = /\/series\/(?:([\w-]+)\/)?metadata answered 404$/.exec(why);
  const text = !absent ? why.replace(/^refused: /, "") : `${absent[1] ? `series ${absent[1]}` : "the series"} is not on this server`;
  return { className: "refused", text: `NOT SHOWN — ${text}` };
}

/** The overlay's line: the route, the wire bytes and the decode time of `about`, then, on its own frames, the optimal-quality series `lossy`'s parameters. */
export function overlayText(about, quality, lossy) {
  const kb = about.wireBytes === undefined ? "?" : (about.wireBytes / 1024).toFixed(1);
  const ms = about.decodeMs === undefined ? "?" : about.decodeMs.toFixed(1);
  const cut = lossy?.bitsStored ? ` depth cut of ${lossy.bitsStored}` : "";
  const series = lossy && quality !== "lossless" ? ` · Q ${lossy.q} · G ${lossy.g} · ${lossy.depth}-bit${cut}` : "";
  const route = about.refusal ? `${about.route} after WebCodecs refused: ${about.refusal}` : about.route ?? "?";
  return `${route} · ${kb} KB · decode ${ms} ms${series}`;
}

/** The status line's error while `shown` is painted, but a lossless check its frame passed, a lost ask its frame was shown after or a paint's or painter's loss before its restore (each at an `errors.length`); errors count frames from 1. */
export const lastError = (errors, shown, errorsWhenShown = new Map(), restoredAt = 0) =>
  errors.findLast((e, k) => !(shown?.quality === "lossless" && e.startsWith(`frame ${shown.i + 1}: lossless: `)) && !(k < errorsWhenShown.get(askedAgain(e)))
    && !(k < restoredAt && /^worker: paint(er)?: /.test(e)));
/** The painter's last word kept two ways: the renderer's `name` for the report, null until one is named; the words the status line `shows`. */
export const rendererOf = ({ renderer, error } = {}) => ({ name: renderer ?? null, shows: renderer ?? error ?? "starting" });
const askedAgain = (e) => Number(/^frame (\d+): (?!lossless: ).*; asked again$/.exec(e)?.[1]) - 1;

const VIEW = "AV1 view";
const LABELS = {
  optimal: VIEW,
  asking: `${VIEW} · fetching lossless…`,
  lossless: "✓ Lossless",
  failed: `Lossless check failed · ${VIEW} shown`,
  waiting: "Not ready · lossless asked again when connected",
  unpaired: `${VIEW} · no lossless copy to come`,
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

/** The slice's number over the picture, `48 / 96`, marked ` · …` while the slice under the hand, `current`, is not `settled`: painted, or withheld for good. */
export const numberOf = (current, n, settled) => `${current + 1} / ${n}${settled === current ? "" : " · …"}`;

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

const NOTICE_CLOSED = "wt-pacs.notice";

/** The notice's words for a browser not built on Chromium, else null; every browser on an iPhone or iPad is WebKit, so none is named to install there. */
export function noticeOf({ userAgent, maxTouchPoints }) {
  const { engine, system } = browserOf(userAgent, maxTouchPoints);
  // An app's web view on iOS sends no `Safari/`, and an app chooses its engine: client/README.md §The notice.
  if (engine === "chromium" || (system === "ios" && !/Safari\//.test(userAgent))) return null;
  return system === "ios" ? "On an iPhone or iPad the viewer may be slow or not work properly: this device's browsers are not fully supported yet."
    : "Made for Chrome, Edge and other Chromium browsers. In this browser it may be slow or not work properly.";
}

/** Puts the notice due to this browser on top of `doc`'s body, until its button hides it for good; returns it, or null where none is due or it was closed. */
export function noticeOn(doc, nav = globalThis.navigator, storage = globalThis.localStorage) {
  const text = noticeOf(nav);
  const closed = () => { try { return storage.getItem(NOTICE_CLOSED) === "1"; } catch { return false; } };
  if (text === null || closed()) return null;
  const notice = Object.assign(doc.createElement("p"), { id: "notice" });
  const close = Object.assign(doc.createElement("button"), { type: "button", textContent: "×", title: "Close" });
  close.setAttribute("aria-label", "Close");
  close.onclick = () => {
    notice.hidden = true;
    try { storage.setItem(NOTICE_CLOSED, "1"); } catch {}
  };
  notice.append(text, close);
  doc.body.prepend(notice);
  return notice;
}
