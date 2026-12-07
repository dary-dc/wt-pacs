// What time.mjs adds to each page it times: docs/client/evidence/preview-vs-preview.md §10.
/**
 * The view worker's own metrics, asked every POLL_MS by the lab with ids the page never uses, their replies kept from
 * the page's handler: frames held ahead of frame 0 (any form) and the bytes that arrived on the series' session.
 */
export const OBSERVER = () => {
  const W = globalThis.Worker;
  const LAB = 1e9, BOOT = LAB - 1;
  globalThis.__lab = { seen: {}, polls: 0 };
  globalThis.Worker = class extends W {
    constructor(url, opts) {
      super(url, opts);
      if (String(url).includes("view-worker")) globalThis.__lab.worker = this;
    }
    set onmessage(h) {
      super.onmessage = h && ((e) => {
        if (e.data?.kind !== "reply" || e.data.id < BOOT) return h.call(this, e);
        if (e.data.id === BOOT) globalThis.__lab.boot = e.data.value?.boot ?? null;
        else globalThis.__lab.reply(e.data.value);
      });
    }
    get onmessage() { return super.onmessage; }
  };
  const lab = globalThis.__lab;
  /** The workers' start stamps (epoch ms), the downloader's dial and session open among them, as the first stored frame carries them. */
  lab.askBoot = () => lab.worker.postMessage({ kind: "ledger", id: BOOT, flip: false });
  addEventListener("visibilitychange", () => { if (document.hidden) lab.hidden = true; });
  lab.reply = (m) => {
    if (!m) return void (lab.unanswered = (lab.unanswered ?? 0) + 1);  // asked before the view worker had its session
    const t = performance.now();
    lab.polls += 1;
    const bytes = m.arrivals?.bytes ?? 0;
    if (bytes && lab.firstByte === undefined) lab.firstByte = t;
    if (bytes !== lab.bytes) lab.lastByte = t;
    lab.bytes = bytes;
    if (lab.w !== undefined && lab.seen.first !== undefined && m.decodedAhead >= lab.w - 1) lab.seen.viewable ??= t;
    lab.ahead = m.decodedAhead;
    if (m.link && lab.link === undefined) lab.link = { ...m.link, t };
    if (lab.seen.first !== undefined && m.decodeMs != null) lab.firstDecodeMs ??= m.decodeMs;
  };
  let k = 0;
  setInterval(() => lab.worker?.postMessage({ kind: "metrics", id: LAB + k++ }), 50);  // POLL_MS: serialized into the page, so a literal
  new MutationObserver(() => {
    const t = document.getElementById("status")?.textContent ?? "";
    if (/first picture/.test(t) || document.getElementById("quality")?.hidden === false || /resolution preview/.test(document.getElementById("mark")?.textContent)) lab.seen.first ??= performance.now();
    if (/fill \d+ ms/.test(t)) lab.seen.fill ??= performance.now();
  }).observe(document, { childList: true, characterData: true, subtree: true });
};

