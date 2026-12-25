// What the page shows of its start, read every 5 s by the Android shells: docs/native/evidence/viewer-in-tauri.md §Where the start stops.
// `pending`: each file the page's HTML asks that has not ended.
JSON.stringify((() => {
  const path = (u) => u.replace(location.origin, "");
  const entries = performance.getEntriesByType("resource");
  const ended = new Set(entries.map((e) => e.name));
  const asked = [...document.querySelectorAll("link[rel=modulepreload], link[rel=preload], script[src]")].map((l) => l.href || l.src);
  return {
    status: document.getElementById("status")?.textContent ?? null,
    readyState: document.readyState,
    resources: entries.map((e) => `${path(e.name)} ${Math.round(e.responseEnd)}`).slice(-8),
    pending: asked.filter((u) => !ended.has(u)).map(path),
  };
})())
