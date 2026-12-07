// The client's files as an arm is served them: each edit a text the tip must hold once, or the run stops.
// cache-options.md §8.6; nothing here reaches the product.

function edit(source, file, pairs) {
  return pairs.reduce((s, [a, b]) => {
    if (s.split(a).length !== 2) throw new Error(`${file} no longer holds once: ${a}`);
    return s.replace(a, () => b);
  }, source);
}

/** Every arm: the shown event's stamps, arrival and draw, and each frame the controller takes, as REVISIT-COST's. */
const TELEMETRY = [
  ["const about = ({ route, refusal, wireBytes, stamps }) => ({ route, refusal, wireBytes,", "const about = ({ route, refusal, wireBytes, stamps, arrived, drawn }) => ({ route, refusal, wireBytes, stamps, arrived, drawn,"],
  ["about: about(f.info) })", "about: about({ ...f.info, arrived: f.arrived, drawn }) })"],
  ["  take(f) {\n", "  take(f) {\n    this.#emit(\"lab-frame\", { k: f.frameIndex, stamps: f.info.stamps });\n"],
];

/** D's store: misses it holds are read there, a frame let go is counted written or not, each arrival wakes the writer. */
const STORE = [
  ["if (same(misses, this.#owed) && decoded === this.#owedDecoded) return misses;\n    this.asked = this.#owed = misses;\n    this.askedDecoded = this.#owedDecoded = decoded;\n    this.downloader?.want(misses, decoded);\n    return misses;",
    "if (same(misses, this.#owed) && decoded === this.#owedDecoded) return this.sent;\n    this.asked = this.#owed = misses;\n    this.#owedDecoded = decoded;\n    this.sent = globalThis.__arm?.divert(misses) ?? misses;\n    this.askedDecoded = this.sent.filter((i) => this.#wanted.has(i)).length;\n    this.downloader?.want(this.sent, this.askedDecoded);\n    return this.sent;"],
  ["if (!same(this.#owed, sent)) downloader.want(this.#owed, this.#owedDecoded);", "if (!same(this.sent, sent)) downloader.want(this.sent, this.askedDecoded);"],
  ["while (this.#frames.size > this.#budget) this.#frames.delete(this.#farthest());", "while (this.#frames.size > this.#budget) {\n      const k = this.#farthest();\n      globalThis.__arm?.letGo(k);\n      this.#frames.delete(k);\n    }"],
  ["    this.#arrived(i, frame);\n", "    this.#arrived(i, frame);\n    globalThis.__arm?.arrived();\n"],
];

const WORKER = (arm) => [
  ["let controller = null;\n", `let controller = null;\nconst ARM = ${JSON.stringify(arm)};\nlet armReady = null;\n`],
  ["  controller = new Controller({ meta, fillMode, keepAhead, paint, emit, size });\n",
    "  controller = new Controller({ meta, fillMode, keepAhead, paint, emit, size });\n" +
    "  armReady = Promise.all([import(ARM.module), import(\"../decode/xxh3.js\").then((m) => m.hasher())]).then(async ([m, h]) => {\n" +
    "    globalThis.__arm = await m.attach(controller, { ...ARM, n: meta.frameCount }, { root: () => navigator.storage.getDirectory(), digest: (b) => h.init().update(b).digest(\"hex\"), now });\n" +
    "  });\n"],
  ["async function connect({ port, url, certHash, opts, issuedAt, sent }) {\n", "async function connect({ port, url, certHash, opts, issuedAt, sent }) {\n  await armReady;\n"],
  ["  trigger: ", "  armStats: () => postMessage({ kind: \"event\", type: \"lab-arm\", stats: globalThis.__arm?.stats() ?? null }),\n  trigger: "],
];

/** `sources` by path; `arm` D's settings or null; `budgetMiB` M's window or null; `start` the slice the visit opens at. */
export function patched(sources, { arm = null, budgetMiB = null, start = 0 }) {
  const c = "client/view/controller.js", s = "client/view/store.js", w = "client/view/view-worker.js", v = "client/viewer/viewer.js";
  const out = { [c]: edit(sources[c], c, [
    ...TELEMETRY,
    ...(budgetMiB ? [["const VIEW_MEMORY = 256 * 2 ** 20;", `const VIEW_MEMORY = ${budgetMiB} * 2 ** 20;`]] : []),
    ...(start ? [["  current = 0;\n", `  current = ${start};\n`]] : []),
  ]) };
  const storeEdits = [...(arm ? STORE : []), ...(start ? [["  near = 0;\n", `  near = ${start};\n`]] : [])];
  if (storeEdits.length) out[s] = edit(sources[s], s, storeEdits);
  if (arm) out[w] = edit(sources[w], w, WORKER(arm));
  out[v] = edit(sources[v], v, [["firstWant: !keepAhead ? wantFrom(0, n,", `firstWant: !keepAhead ? await globalThis.__labFirst(wantFrom(${start}, n,`],
    ["memoryWindow(m), m.lossy?.g) : undefined,", "memoryWindow(m), m.lossy?.g)) : undefined,"]]);
  return out;
}
