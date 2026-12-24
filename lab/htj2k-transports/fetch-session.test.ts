/**
 * The fill shape's carrier against a fake `fetch` of a `series.bin` that honours Range — run with:
 *   bash lab/htj2k-transports/build.sh && node lab/htj2k-transports/dist/fetch-session.test.mjs
 */

import { TransportSession, type FrameResult } from "./fetch-session.ts";

const FRAMES = 10;
const BODY = 5000;
const ranges: [number, number][] = Array.from({ length: FRAMES }, (_, i) => [i * (BODY + 8), BODY + 8]);
const series = new Uint8Array(FRAMES * (BODY + 8));
for (let i = 0; i < FRAMES; i++) {
  const view = new DataView(series.buffer, i * (BODY + 8));
  view.setUint32(0, 4 + BODY, false);
  view.setUint32(4, i, false);
  for (let k = 0; k < BODY; k++) series[i * (BODY + 8) + 8 + k] = (i * 31 + k) & 255;
}
const bodyOf = (i: number) => series.subarray(ranges[i][0] + 8, ranges[i][0] + 8 + BODY);

/** Serves `series` by Range in 1000-byte chunks; the first GET stops at byte `holdAt` and waits, until aborted. */
function fakeFetch(holdAt: number) {
  const asked: string[] = [];
  globalThis.fetch = (async (url: string, init: { headers?: Record<string, string>; signal?: AbortSignal }) => {
    if (url.endsWith("index.json")) return new Response(JSON.stringify({ ranges }));
    const range = init.headers?.Range ?? "";
    asked.push(range);
    const [a, b] = range.slice("bytes=".length).split("-").map(Number);
    const stop = asked.length === 1 ? holdAt : b + 1;
    const body = new ReadableStream<Uint8Array>({
      start(c) {
        init.signal?.addEventListener("abort", () => c.error(new DOMException("aborted", "AbortError")));
        for (let at = a; at < stop; at += 1000) c.enqueue(series.slice(at, Math.min(at + 1000, stop)));
        if (stop === b + 1) c.close();
      },
    });
    return new Response(body, { status: 206 });
  }) as typeof fetch;
  return asked;
}

const tick = () => new Promise((r) => setTimeout(r, 20));
const same = (a: Uint8Array, b: Uint8Array) => a.length === b.length && a.every((v, k) => v === b[k]);

let failed = 0;
function assert(cond: boolean, msg: string) {
  console[cond ? "log" : "error"](cond ? "ok:" : "FAIL:", msg);
  if (!cond) failed += 1;
}

/**
 * The opening fill's connect returns while its GET is open; an ask aborts that GET and fetches its frame's range; the
 * next fill asks from the first byte the aborted GET did not deliver, not from its frame's head; every frame is whole.
 */
async function theFillResumesFromTheFirstByteNotReceived() {
  const holdAt = ranges[3][0] + 1234;
  const asked = fakeFetch(holdAt);
  const landed = new Map<number, Uint8Array>();
  const onFrame = (f: FrameResult) => landed.set(f.frameIndex, f.bytes.slice());
  const fill = { from: 0, to: FRAMES - 1, onFrame, onError: () => {} };
  const session = await Promise.race([
    TransportSession.connect("https://get/series.bin?index=https://page/index.json", "", { fill }),
    tick().then(() => tick()).then(() => null),
  ]);
  assert(session !== null, "connect returns while the opening fill's GET is still open");
  if (!session) return;
  await tick();
  assert([0, 1, 2].every((i) => landed.has(i)) && !landed.has(3), `frames 0-2 landed before the hold, saw ${[...landed.keys()]}`);
  const asked7 = await session.requestFrame(7);
  assert(asked[1] === `bytes=${ranges[7][0]}-${ranges[7][0] + ranges[7][1] - 1}`, `the ask GETs frame 7's range, saw ${asked[1]}`);
  assert(same(asked7.bytes, bodyOf(7)), "frame 7 lands whole");
  session.fillFrames(3, 6, onFrame);
  await tick();
  assert(asked[2] === `bytes=${holdAt}-${ranges[6][0] + ranges[6][1] - 1}`, `the fill resumes at byte ${holdAt}, saw ${asked[2]}`);
  assert([0, 1, 2, 3, 4, 5, 6].every((i) => landed.has(i) && same(landed.get(i)!, bodyOf(i))), "frames 0-6 land whole");
  session.close();
}

await theFillResumesFromTheFirstByteNotReceived();
if (failed) console.error(`${failed} failed`);
process.exit(failed ? 1 : 0);
