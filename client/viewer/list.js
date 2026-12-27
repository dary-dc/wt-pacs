/** `/` on a host of several series: one row a study, a link for each way the host opens it. client/README.md §The viewer, *Several series* */
import { dialFields } from "./dial-link.js";
import { checkPair, deliveryOf, pairOf } from "./pair.js";
import { choosePreset, chosen, DEFAULT_PRESET, PRESETS } from "../view/presets.js";
import { noticeOn, withExtras } from "./screen.js";

const json = (u) => fetch(u).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${u} answered ${r.status}`))));
/** A series' link; an AV1 view's dials at once where its host's port is known: viewer/dial-link.js. */
function open(id, { delivery, meta, port } = {}) {
  const fields = port && meta?.lossy ? dialFields(meta, port) : {};
  return `/?${new URLSearchParams({ series: id, ...(delivery && { delivery }), ...fields })}`;
}

/** The exact series an AV1 view names, where the viewer accepts the pair; else undefined, and the series keeps its own row. */
function exactOf(id, meta) {
  try {
    const exact = pairOf(meta.get(id))?.id;
    if (!meta.has(exact)) return undefined;
    checkPair(meta.get(id), meta.get(exact));
    return exact;
  } catch {
    return undefined;
  }
}

/** A study's links: each AV1 view of it, then its exact series and its resolution preview through the first view. client/README.md §Deliveries */
function waysOf(views, meta, port) {
  const g = (v) => meta.get(v).lossy.g;
  const name = (v) => {
    if (views.length === 1) return "AV1 view";
    const q = views.some((w) => w !== v && g(w) === g(v)) ? `, Q ${meta.get(v).lossy.q}` : "";
    return `AV1 view, ${g(v) === 1 ? "single frames" : `groups of ${g(v)}`}${q}`;
  };
  const level = deliveryOf(meta.get(views[0]), "level").id;
  return [
    ...views.map((v) => ({ text: name(v), href: open(v, { meta: meta.get(v), port }) })),
    { text: "exact series", href: open(views[0], { delivery: "exact" }) },
    ...(meta.get(level)?.resolutionPreview ? [{ text: "resolution preview", href: open(views[0], { delivery: "level" }) }] : []),
  ];
}

/**
 * The list's rows from the host's ids and their metadata, in the ids' order: an exact series that AV1 views name is one row,
 * its views and deliveries its links; a level series is never a row; any other id is a row of its own, its id the link.
 * `port`, where a dialling link may carry it (`dialPort`): its transport's, which the views' links carry.
 */
export function rowsOf(ids, metas, port) {
  const meta = new Map(ids.map((id, k) => [id, metas[k]]));
  const views = new Map();
  for (const id of ids) {
    const e = exactOf(id, meta);
    if (e && meta.get(e).resolutionPreview === undefined) views.set(e, [...(views.get(e) ?? []), id]);
  }
  const inStudy = new Set([...views.values()].flat());
  return ids.flatMap((id) => {
    const m = meta.get(id);
    if (m.resolutionPreview !== undefined || inStudy.has(id)) return [];
    const size = m.width && m.height ? `${m.width}×${m.height}` : "";
    const about = [m.modality ?? "", `${m.frameCount} frames`, size];
    if (views.has(id)) return [{ name: id, about, ways: waysOf(views.get(id), meta, port) }];
    return [{ name: id, href: open(id, { meta: m, port }), about, ways: m.lossy ? [{ text: `AV1 view of ${m.exactSeries}` }] : [] }];
  });
}

/** What the viewer loads before its first picture, its decoders' apart: fetched while the list is read, so a first visit's click finds it cached. docs/client/evidence/list-preload.md */
const VIEWER_CODE = [
  "viewer/head.js", "viewer/viewer.js", "viewer/fullscreen.js", "viewer/pair.js", "viewer/dial-link.js", "viewer/screen.js", "viewer/slider.js", "viewer/touch.js", "viewer/telemetry.js",
  "view/view.js", "view/view-worker.js", "view/controller.js", "view/presets.js", "view/store.js", "view/clock.js",
  "transport/consumer.js", "transport/downloader.js", "transport/cache.js", "transport/ts/dist/session.js",
  "decode/decoder.js", "decode/frame-buffer.js", "decode/xxh3.js", "decode/depth-cut.js", "decode/wasm-glue.js", "decode/wasm/build/manifest.sha256",
  "paint/paint-worker.js", "paint/voi.js",
];
const DECODER_CODE = {
  av1: ["av1.js", "av1-payload.js", "av1-frame.js", "av1-dav1d.js", "av1-webcodecs.js", "av1-probe.js", "wasm/built/dav1d/dav1d.js", "wasm/built/dav1d/dav1d.wasm"],
  htj2k: ["htj2k.js", "wasm/built/openjph/openjph.js", "wasm/built/openjph/openjph.wasm"],
  digests: ["wasm/built/xxh3/xxh3.wasm"],
};

/** The viewer's code and the decoders the listed series name, as head.js preloads them for one; paths under the client's root. */
export function codeOf(metas) {
  const decoders = new Set(metas.flatMap((m) => [m.codec === "av1" ? "av1" : "htj2k", ...(m.digests ? ["digests"] : [])]));
  return [...VIEWER_CODE, ...[...decoders].flatMap((d) => DECODER_CODE[d].map((f) => `decode/${f}`))];
}

/**
 * The port a dialling link carries: the transport's, where it is this page's host, the browser trusts its certificate (none pinned)
 * and it names the TypeScript client, the one a dialling page loads before the file lands; else undefined.
 */
export function dialPort({ wt_url, cert_sha256, client = "ts" }, hostname = location.hostname) {
  const u = URL.canParse(wt_url) ? new URL(wt_url) : null;
  return !cert_sha256 && client === "ts" && u?.protocol === "https:" && u.hostname === hostname ? Number(u.port || 443) : undefined;
}

/** The *Data usage* setting's choices in order of data used, the one this browser keeps chosen, else the default. */
export function usageChoices(storage = globalThis.localStorage) {
  const kept = chosen(storage) ?? DEFAULT_PRESET;
  return Object.entries(PRESETS).map(([name, { says }]) => ({ name, says, on: name === kept }));
}

const linkOr = ({ text, href }, q) => (href ? Object.assign(document.createElement("a"), { href: withExtras(href, q), textContent: text }) : text);

const body = globalThis.document?.getElementById("series");
if (body) {
  noticeOn(document);
  try {
    const [ids, transport] = await Promise.all([json("/series/index.json"), json("/wt/dev-transport.json").catch(() => ({}))]);
    const port = dialPort(transport);
    const metas = await Promise.all(ids.map((id) => json(`/series/${encodeURIComponent(id)}/metadata`)));
    const rows = rowsOf(ids, metas, port);
    const draw = (q) => body.replaceChildren(...rows.map((row) => {
      const tr = document.createElement("tr");
      tr.insertCell().append(linkOr({ text: row.name, href: row.href }, q));
      for (const text of row.about) tr.insertCell().textContent = text;
      const ways = tr.insertCell();
      row.ways.forEach((w, k) => ways.append(...(k ? [" · "] : []), linkOr(w, q)));
      return tr;
    }));
    const q = new URLSearchParams(location.search);
    const extras = document.getElementById("extras");
    for (const box of extras.elements) box.checked = q.get(box.name) === "1";
    document.getElementById("usage").append(...usageChoices().map(({ name, says, on }) => {
      const label = document.createElement("label");
      label.append(Object.assign(document.createElement("input"), { type: "radio", name: "usage", value: name, checked: on }), says);
      return label;
    }));
    extras.onchange = ({ target }) => {
      if (target.name === "usage") return choosePreset(target.value);
      const chosen = new URLSearchParams(new FormData(extras));
      history.replaceState(null, "", withExtras("/", chosen));
      draw(chosen);
    };
    extras.hidden = false;
    // Offered where the transport file names where reports are kept: docs/adr/telemetry-in-production.md §10.
    document.getElementById("telemetry").hidden = !transport.reports_url;
    draw(q);
    for (const u of codeOf(metas)) fetch(new URL(`../${u}`, import.meta.url), { priority: "low" }).then((r) => r.arrayBuffer()).catch(() => {});
  } catch (e) {
    body.textContent = `error: ${e.message}`;
  }
}
