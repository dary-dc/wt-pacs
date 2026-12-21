// node lab/session-survival/fetch-range.test.mjs — the fetch arm's ranged read and its retry (fetch-range.js) on a fake
// fetch: docs/transport/evidence/h3-fetch.md §The rule for the phone's cells with S.
import { fetchRange, RETRY_MS } from "./fetch-range.js";

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};

const FILE = Uint8Array.from({ length: 10_000 }, (_, k) => (k * 7) % 251);

/** A server answering `bytes=<from>-<last>` with 206 in 1 000 B chunks; `plan[n]` breaks the n-th GET: `reject` before any
 *  response, `error@B` erroring the body after B bytes, `short@B` ending it cleanly after B bytes, `status` answering 200
 *  whole, `to-end` answering to the file's end whatever `last` was asked. */
function fakeIo(plan = {}) {
  let t = 0;
  const rows = [];
  const io = {
    now: () => t,
    sleep: async (ms) => { t += ms; },
    settled: (row, outcome) => Object.assign(row, outcome),
    fetch: (path, from, last, meta) => {
      const n = rows.length;
      const row = { path, from, last, ...meta };
      rows.push(row);
      const how = plan[n] ?? "";
      if (how === "reject") return Object.assign(row, { response: Promise.reject(new TypeError("Failed to fetch")) });
      const cut = how.startsWith("error@") ? Number(how.slice(6)) : Infinity;
      const short = how.startsWith("short@") ? Number(how.slice(6)) : Infinity;
      const status = how === "status" ? 200 : 206;
      const start = status === 200 ? 0 : from;
      const end = status === 200 || how === "to-end" ? FILE.length : Math.min(last + 1, FILE.length);
      let at = start;
      const body = new ReadableStream({
        pull(c) {
          t += 10;
          if (at - start >= cut) return c.error(new TypeError("network error"));
          if (at >= end || at - start >= short) return c.close();
          c.enqueue(FILE.slice(at, Math.min(at + 1000, end)));
          at = Math.min(at + 1000, end);
        },
      });
      const headers = new Headers(status === 206 ? { "Content-Range": `bytes ${from}-${end - 1}/${FILE.length}` } : {});
      return Object.assign(row, { response: Promise.resolve(new Response(body, { status, headers })) });
    },
  };
  return { io, rows };
}

const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);

/** An unbroken read is one GET from byte 0, every byte delivered, no retry. */
{
  const { io, rows } = fakeIo();
  const body = await fetchRange(io, "all", FILE.length, { kind: "fill" }, 600_000);
  check(same(body, FILE), "unbroken: the body");
  check(rows.length === 1 && rows[0].from === 0 && rows[0].retry === false && rows[0].ok, "unbroken: one GET, no retry");
}

/** A body errored after 3 000 B is asked again 1 s later from byte 3 000, marked a retry, and the bytes join whole. */
{
  const { io, rows } = fakeIo({ 0: "error@3000" });
  const seen = [];
  const body = await fetchRange(io, "all", FILE.length, { kind: "fill" }, 600_000, (h) => seen.push(h));
  check(same(body, FILE), "errored body: the body joined whole");
  check(rows.length === 2 && rows[1].from === 3000 && rows[1].retry === true, `errored body: retried from 3000 (${JSON.stringify(rows.map((r) => r.from))})`);
  check(rows[0].ok === false && rows[0].to === 3000 && /network error/.test(rows[0].error), "errored body: the first GET's error and its bytes");
  check(seen.at(-1) === FILE.length && seen.every((h, i) => i === 0 || h > seen[i - 1]), "errored body: onBytes rises to the length");
}

/** A rejected fetch() is asked again after RETRY_MS from the same byte. */
{
  const { io, rows } = fakeIo({ 0: "reject", 1: "reject" });
  const t0 = io.now();
  await fetchRange(io, "f/001", FILE.length, { kind: "frame", i: 1 }, 600_000);
  check(rows.length === 3 && rows.every((r) => r.from === 0), "rejected: asked again from 0");
  check(io.now() - t0 >= 2 * RETRY_MS, "rejected: each retry waits RETRY_MS");
}

/** An answer that is not the asked range (a 200 whole) is an error, not bytes appended at the wrong offset. */
{
  const { io, rows } = fakeIo({ 0: "error@4000", 1: "status" });
  const body = await fetchRange(io, "all", FILE.length, {}, 600_000);
  check(same(body, FILE), "wrong range: the body still whole");
  check(rows.length === 3 && rows[1].ok === false && /status 200/.test(rows[1].error) && rows[2].from === 4000, "wrong range: refused, asked again");
}

/** Past giveUpMs the read rejects with the last error rather than asking forever. */
{
  const plan = Object.fromEntries([...Array(50).keys()].map((n) => [n, "reject"]));
  const { io, rows } = fakeIo(plan);
  let error = null;
  await fetchRange(io, "all", FILE.length, {}, 5_000).catch((e) => { error = e; });
  check(error instanceof TypeError, "give up: rejects");
  check(rows.length >= 5 && rows.length <= 7, `give up: about giveUpMs / RETRY_MS GETs (${rows.length})`);
}

/** A read shorter than the file asks only its bytes, ends at its length, and takes them whole: a fill of fewer frames than
 *  the series. */
{
  const { io, rows } = fakeIo({ 0: "error@3000" });
  const body = await fetchRange(io, "all", 6_500, { kind: "fill" }, 600_000);
  check(same(body, FILE.slice(0, 6_500)), "shorter read: the body");
  check(rows.length === 2 && rows.every((r) => r.last === 6_499) && rows[1].from === 3000 && rows[1].ok,
    `shorter read: asked to its last byte, once again after the error (${JSON.stringify(rows.map((r) => [r.from, r.last, r.ok]))})`);
}

/** An answer running past the asked last byte is refused before any byte is kept, not written past the buffer. */
{
  const { io, rows } = fakeIo({ 0: "to-end" });
  const body = await fetchRange(io, "all", 6_500, {}, 600_000);
  check(same(body, FILE.slice(0, 6_500)), "past the last byte: the body from the next GET");
  check(rows.length === 2 && rows[0].ok === false && /Content-Range bytes 0-9999/.test(rows[0].error) && rows[1].ok,
    `past the last byte: refused by its Content-Range (${rows[0].error})`);
}

/** A body that ends cleanly short of the length is an error, asked again from the first byte not read. */
{
  const { io, rows } = fakeIo({ 0: "short@2000" });
  const body = await fetchRange(io, "all", FILE.length, {}, 600_000);
  check(same(body, FILE), "short body: the body whole");
  check(rows.length === 2 && /body ended at 2000/.test(rows[0].error) && rows[1].from === 2000, "short body: refused, asked again from 2000");
}

if (failed) {
  console.error(`${failed} failed`);
  process.exit(1);
}
console.log("fetch-range: ok");
