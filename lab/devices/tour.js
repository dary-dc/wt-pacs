/** The phone tour's walk: a card, the store emptied, the viewer in the frame under one thin line, and what each open measured. lab/devices/README.md §The tour */

const q = new URLSearchParams(location.search);
const token = q.get("round");
const lineEl = document.getElementById("line");
const partEl = document.getElementById("part");
const cardEl = document.getElementById("card");
const HELLO_MS = 1500;
const CARD_MS = 2500;
const FAILED_MS = 3000;
const FIRST_MS = 30000;
const PART_MS = 90000;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
/** The dry walk's screenshot, and whether the line or the card runs off the screen. */
const shot = (name) => post("shot", { name, overflow: { line: lineEl.scrollWidth > lineEl.clientWidth, card: cardEl.scrollHeight > cardEl.clientHeight || cardEl.scrollWidth > cardEl.clientWidth } });
const post = (what, body) => fetch(`/tour/${what}?round=${token}`, { method: "POST", body: JSON.stringify(body ?? {}) }).catch(() => {});
// A number and its unit never split at a line's end: a no-break space between them.
const time = (ms) => (ms < 1000 ? `${Math.round(ms)}\u00a0ms` : `${(ms / 1000).toFixed(1)}\u00a0s`);
const mb = (bytes) => `${(bytes / 1e6).toFixed(1)}\u00a0MB`;
const el = (tag, text, className) => Object.assign(document.createElement(tag), { textContent: text, className: className ?? "" });

const plan = await fetch(`/tour/plan.json?round=${token}`).then((r) => r.json());
let lock = null;
const keepAwake = () => navigator.wakeLock?.request("screen").then((l) => (lock = l), () => {});
document.addEventListener("visibilitychange", () => document.visibilityState === "visible" && keepAwake());
keepAwake();
await post("hello");
await sleep(HELLO_MS);

const results = [];
for (const part of plan.parts) results.push(await walk(part));
card([el("h1", "The parts side by side"), table(results), el("p", "Each time is from that part's own open, by its page's clock.", "small")]);
line("done");
await shot("end");
await post("end", { results });
lock?.release();

function card(children) {
  cardEl.replaceChildren(...children);
  cardEl.hidden = false;
}

function line(text, failed = false) {
  lineEl.textContent = text;
  lineEl.className = failed ? "failed" : "";
}

/** The whole series' time and bytes; for a delivery that brings only what is near the reader, the bytes brought so far. */
function broughtText({ whole, received }) {
  if (whole) return `whole series in ${time(whole.ms)}, ${mb(whole.bytes)}`;
  return `near the reader: ${mb(received?.bytes ?? 0)}`;
}

function lineOf(result) {
  const { name, first, failure } = result;
  if (failure) return line(`${name} · failed: ${failure}`, true);
  line(`${name} · first picture ${first === null ? "…" : time(first)} · ${broughtText(result)}`);
}

function bytesOf({ bytes, exactBytes }) {
  if (bytes === exactBytes) return `The whole series in this form: ${mb(bytes)}, the original pixels.`;
  return `The whole series in this form: ${mb(bytes)}, against ${mb(exactBytes)} for the original pixels (${Math.round((100 * bytes) / exactBytes)}\u00a0%).`;
}

function table(rows) {
  const t = document.createElement("table");
  const row = (cells, tag) => {
    const r = document.createElement("tr");
    r.append(...cells.map((c) => el(tag, c)));
    t.append(r);
  };
  row(["part", "first picture", "brought"], "th");
  for (const r of rows) row([r.name, r.failure ? "failed" : time(r.first), r.failure ? "–" : broughtText(r)], "td");
  return t;
}

/** The store found empty three times in a row after emptying it: a write the last viewer left can still land. */
async function wipe() {
  const root = await navigator.storage.getDirectory();
  for (let empty = 0, tries = 0; tries < 40; tries += 1) {
    const names = [];
    for await (const name of root.keys()) names.push(name);
    empty = names.length ? 0 : empty + 1;
    if (empty >= 3) return true;
    for (const name of names) await root.removeEntry(name, { recursive: true }).catch(() => {});
    await sleep(100);
  }
  return false;
}

async function walk(part) {
  const result = { k: part.k, name: part.name, bytes: part.bytes, first: null, whole: null, received: null, failure: null };
  partEl.src = "about:blank";
  card([el("h1", part.name), el("p", part.words), el("p", bytesOf(part)), el("p", part.setting, "small")]);
  line(`next: ${part.name}`);
  const [emptied] = await Promise.all([wipe(), sleep(CARD_MS)]);
  await shot(`${part.k}-card`);
  if (!emptied) result.failure = "the store was not emptied before it";
  else await open(part, result);
  await shot(`${part.k}-end`);
  if (result.failure) await sleep(FAILED_MS);
  await post("result", result);
  return result;
}

/** The part's open in the frame, until its hook says done or failed, or the walk's own clock runs out. */
function open(part, result) {
  return new Promise((resolve) => {
    const end = (failure) => {
      if (failure && !result.failure) result.failure = failure;
      lineOf(result);
      removeEventListener("message", heard);
      clearTimeout(noFirst);
      clearTimeout(noEnd);
      resolve();
    };
    const heard = ({ source, data }) => {
      if (source !== partEl.contentWindow || data?.tour !== token) return;
      if (data.kind === "first") result.first = data.ms;
      if (data.kind === "whole") result.whole = { ms: data.ms, bytes: data.bytes };
      if (data.kind === "received") result.received = { frames: data.frames, bytes: data.bytes, entries: data.entries };
      if (data.kind === "done") return end();
      if (data.kind === "failed") return end(data.why);
      lineOf(result);
    };
    const noFirst = setTimeout(() => result.first === null && end(`no first picture in ${FIRST_MS / 1000} s`), FIRST_MS);
    const noEnd = setTimeout(() => end(`not done in ${PART_MS / 1000} s`), PART_MS);
    addEventListener("message", heard);
    lineOf(result);
    partEl.src = `/?${new URLSearchParams({ ...part.query, opts: "{}", tour: token })}`;
    cardEl.hidden = true;
  });
}
