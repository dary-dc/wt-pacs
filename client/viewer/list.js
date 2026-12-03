/** `/` on a host of several series: each series it serves, a link to the viewer on it. client/README.md §The viewer, *Several series* */
const body = document.getElementById("series");
const json = (u) => fetch(u).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${u} answered ${r.status}`))));

/** One row's cells: the link, then what the metadata says of the series. */
function rowOf(id, m) {
  const size = m.width && m.height ? `${m.width}×${m.height}` : "";
  return [id, m.modality ?? "", `${m.frameCount} frames`, size, m.lossy ? `AV1 view of ${m.exactSeries}` : ""];
}

try {
  const ids = await json("/series/index.json");
  const metas = await Promise.all(ids.map((id) => json(`/series/${encodeURIComponent(id)}/metadata`)));
  body.replaceChildren(...ids.map((id, k) => {
    const tr = document.createElement("tr");
    for (const [c, text] of rowOf(id, metas[k]).entries()) {
      const td = tr.insertCell();
      if (c) td.textContent = text;
      else td.append(Object.assign(document.createElement("a"), { href: `/?series=${encodeURIComponent(id)}`, textContent: text }));
    }
    return tr;
  }));
} catch (e) {
  body.textContent = `error: ${e.message}`;
}
