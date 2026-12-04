/** `/` on a host of several series: one row a study, a link for each way the host opens it. client/README.md §The viewer, *Several series* */
import { checkPair, deliveryOf, pairOf } from "./pair.js";
import { withExtras } from "./screen.js";

const json = (u) => fetch(u).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${u} answered ${r.status}`))));
const open = (id, delivery) => `/?series=${encodeURIComponent(id)}${delivery ? `&delivery=${delivery}` : ""}`;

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
function waysOf(views, meta) {
  const g = (v) => meta.get(v).lossy.g;
  const name = (v) => {
    if (views.length === 1) return "AV1 view";
    const q = views.some((w) => w !== v && g(w) === g(v)) ? `, Q ${meta.get(v).lossy.q}` : "";
    return `AV1 view, ${g(v) === 1 ? "single frames" : `groups of ${g(v)}`}${q}`;
  };
  const level = deliveryOf(meta.get(views[0]), "level").id;
  return [
    ...views.map((v) => ({ text: name(v), href: open(v) })),
    { text: "exact series", href: open(views[0], "exact") },
    ...(meta.get(level)?.resolutionPreview ? [{ text: "resolution preview", href: open(views[0], "level") }] : []),
  ];
}

/**
 * The list's rows from the host's ids and their metadata, in the ids' order: an exact series that AV1 views name is one row,
 * its views and deliveries its links; a level series is never a row; any other id is a row of its own, its id the link.
 */
export function rowsOf(ids, metas) {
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
    if (views.has(id)) return [{ name: id, about, ways: waysOf(views.get(id), meta) }];
    return [{ name: id, href: open(id), about, ways: m.lossy ? [{ text: `AV1 view of ${m.exactSeries}` }] : [] }];
  });
}

const linkOr = ({ text, href }, q) => (href ? Object.assign(document.createElement("a"), { href: withExtras(href, q), textContent: text }) : text);

const body = globalThis.document?.getElementById("series");
if (body) {
  try {
    const ids = await json("/series/index.json");
    const metas = await Promise.all(ids.map((id) => json(`/series/${encodeURIComponent(id)}/metadata`)));
    const rows = rowsOf(ids, metas);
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
    extras.onchange = () => {
      const chosen = new URLSearchParams(new FormData(extras));
      history.replaceState(null, "", withExtras("/", chosen));
      draw(chosen);
    };
    extras.hidden = false;
    draw(q);
  } catch (e) {
    body.textContent = `error: ${e.message}`;
  }
}
