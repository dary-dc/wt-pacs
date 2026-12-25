// The channels reader, frames.js, fed a framed stream cut at seeded boundaries:
//   node lab/viewer-shell/channels/frames_test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const here = new URL('.', import.meta.url);

function message(block, seq, size) {
  const bytes = new Uint8Array(size);
  const head = new DataView(bytes.buffer);
  head.setUint32(0, block, true);
  head.setUint32(4, seq, true);
  for (let i = 8; i < size; i++) bytes[i] = (i + 7 * block + 13 * seq) & 0xff;
  return bytes;
}

function framed(kind, body) {
  const out = new Uint8Array(5 + body.length);
  new DataView(out.buffer).setUint32(0, body.length, true);
  out[4] = kind;
  out.set(body, 5);
  return out;
}

// The stream's bytes as a reader that hands them out in pieces of seeded lengths, a third of them 1 to 6 bytes so headers split.
function reader(bytes, seed) {
  let at = 0;
  let s = seed;
  return { read: async () => {
    if (at >= bytes.length) return { done: true };
    s = (s * 1103515245 + 12345) % 2147483648;
    const n = s % 3 === 0 ? 1 + (s % 6) : 1 + (s % 70000);
    const value = bytes.subarray(at, at + n);
    at += n;
    return { value, done: false };
  } };
}

async function run(mutate, seed = 7) {
  const context = vm.createContext({ performance, Uint8Array, DataView, Math, fetch: undefined });
  vm.runInContext(readFileSync(new URL('frames.js', here), 'utf8'), context);
  const sizes = [11, 1_210_937, 11, 300_000];
  const parts = sizes.flatMap((size, seq) => [framed(0, message(3, seq, size)), framed(1, new Uint8Array(4))]);
  mutate(parts);
  const all = new Uint8Array(parts.reduce((n, p) => n + p.length, 0));
  parts.reduce((at, p) => (all.set(p, at), at + p.length), 0);
  const pings = [];
  await vm.runInContext('readStream', context)('scheme-worker', reader(all, seed), (via, kind, buffer, start) =>
    kind === 0 ? context.arrive(via, buffer, start) : pings.push(kind));
  return pings.length !== sizes.length ? 'pings lost' : JSON.parse(JSON.stringify(vm.runInContext('arrivals', context).map(([block, seq, , length, exact]) => [block, seq, length, exact])));
}

/** Every message arrives exact, in order, at its length, and every ping is read as one, however the stream is cut. */
for (let seed = 1; seed <= 40; seed++) {
  assert.deepEqual(await run(() => {}, seed), [[3, 0, 11, true], [3, 1, 1_210_937, true], [3, 2, 11, true], [3, 3, 300_000, true]], `seed ${seed}`);
}

/** A byte changed in flight is caught: that message is not exact, the others are. */
const flipped = await run((parts) => { parts[2][5 + 500_000] ^= 1; });
assert.deepEqual(flipped.map((a) => a[3]), [true, false, true, true]);

/** A length read one short is caught: the messages after it are not all exact or not at their lengths. */
const short = await run((parts) => { new DataView(parts[2].buffer).setUint32(0, 1_210_936, true); });
assert.notDeepEqual(short, [[3, 0, 11, true], [3, 1, 1_210_937, true], [3, 2, 11, true], [3, 3, 300_000, true]]);

console.log('frames_test: 3 claims hold');
