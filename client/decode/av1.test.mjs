// node client/decode/av1.test.mjs — the AV1 payload reader: golden payloads through dav1d-WASM (when
// client/decode/wasm/build/build.sh has run), every refusal payload-format.md names, and the decoder choice.
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const ROOT = fileURLToPath(new URL("../..", import.meta.url));
const PAYLOADS = `${ROOT}client/contract/av1/payloads`;
const OUT = `${ROOT}client/decode/wasm/built/dav1d`;
// The glue is evaluated as a classic script, which in node reaches for require and for fetch on paths.
globalThis.require = createRequire(import.meta.url);
globalThis.__dirname = OUT;
const netFetch = globalThis.fetch;
globalThis.fetch = async (url) => (String(url).startsWith("/") ? new Response(readFileSync(url)) : netFetch(url));

let failed = 0;
let passed = 0;
const check = (ok, what) => {
  if (ok) passed++;
  else {
    failed++;
    console.error(`FAIL ${what}`);
  }
};
const sha = (pixels) => createHash("sha256").update(new Uint8Array(pixels)).digest("hex");
const golden = (rep, name) => new Uint8Array(readFileSync(`${PAYLOADS}/${rep}/${name}.av1`));
const edit = (bytes, at, value) => {
  const b = Uint8Array.from(bytes);
  b[at] = value;
  return b;
};
const u32 = (bytes, at, value) => {
  const b = Uint8Array.from(bytes);
  new DataView(b.buffer).setUint32(at, value, true);
  return b;
};
const refusal = async (decode, bytes) => decode(bytes).then(() => "decoded", (e) => String(e.message));

const { parsePayload } = await import("./av1-payload.js");

/** Every header case payload-format.md lists is refused by name before anything decodes, the lab's lossless forms named as such. */
{
  const g10 = golden("plain", "g10");
  const parse = async (b, n = 1) => parsePayload(b, n);
  const cases = [
    [g10.subarray(0, 15), /under the 16-byte header/, "a short payload"],
    [edit(g10, 0, 2), /version 2, not 1/, "version ≠ 1"],
    [edit(g10, 4, 4), /unknown flag bits 0x4/, "an unknown flag bit"],
    [edit(g10, 6, 1), /pad bytes not zero/, "a pad byte set"],
    [edit(g10, 2, 9), /depth 9, not 8 or 10/, "a depth no stream has"],
    [u32(g10, 8, 5), /offset 5 without signed/, "an offset without signed"],
    [edit(g10, 1, 11), /bits 11 over depth 10/, "bits over the depth"],
    [edit(g10, 1, 8), /depth 10 for 8 bits, not 8/, "a depth not the smallest holding the samples"],
    [u32(g10, 12, 2), /2 frames, 1 expected/, "n ≠ the count expected"],
    [u32(g10, 16, 1e6), /frame 0 overruns the payload/, "a length past the payload"],
    [u32(g10, 12, 1e6), /frame lengths overrun the payload/, "a frame count whose lengths overrun", 1e6],
    [Uint8Array.of(...g10, 0), /1 bytes past the last frame/, "bytes after the last frame"],
    [golden("optimized", "g12"), /split 2: lossless AV1, decoded in the lab only/, "a split payload (lossless AV1)"],
    [golden("optimized", "c8"), /rct: lossless AV1, decoded in the lab only/, "an rct payload (lossless AV1)"],
    [golden("plain", "g12"), /depth 12: lossless AV1, decoded in the lab only/, "a 12-bit payload (lossless AV1)"],
  ];
  for (const [bytes, want, what, n] of cases) {
    const got = await refusal((b) => parse(b, n), bytes);
    check(want.test(got), `header: ${what} is refused by name (${got})`);
  }
  for (const [rep, name] of [["plain", "g8"], ["plain", "g9"], ["plain", "g10"], ["plain", "c8"]]) {
    check((await refusal(parse, golden(rep, name))) === "decoded", `header: ${rep} ${name} parses`);
  }
}

/** Every sample of 8–10 bits, unsigned and signed, placed by av1-frame.js at its depth, is itself. */
{
  const { begin, end } = await import("./av1-frame.js");
  let wrong = 0;
  for (let bits = 1; bits <= 10; bits++) {
    for (const signed of [false, true]) {
      const offset = signed ? 2 ** (bits - 1) : 0;
      const n = 2 ** bits;
      const depth = bits <= 8 ? 8 : 10;
      const heap = Uint16Array.from({ length: n }, (_, u) => u);
      const got = end(begin({ width: n, height: 1, bits: depth, planes: [{ heap, offset: 0, stride: n }] }, { bits, depth, signed, offset }));
      const out = got.info.bitsPerSample > 8 ? (signed ? new Int16Array(got.pixels) : new Uint16Array(got.pixels)) : signed ? new Int8Array(got.pixels) : new Uint8Array(got.pixels);
      let bad = got.range.min !== -offset || got.range.max !== n - 1 - offset;
      for (let u = 0; u < n && !bad; u++) bad = out[u] !== u - offset;
      if (bad) wrong++;
      check(!bad, `place: ${bits}-bit ${signed ? "signed" : "unsigned"} is every sample back`);
    }
  }
  check(wrong === 0, `place: ${wrong} of 20 (bits, sign) cells wrong`);
}

/**
 * A signed 16-bit source of ≤ 8 bits after its offset comes back as its own numbers, read in the type the frame
 * reports, under 8 bits too when its offset passes 128 (docs/av1/payload-format.md §Built,
 * *Corrected 2026-10-30*); −128…127 is the control.
 */
{
  const { begin, end } = await import("./av1-frame.js");
  for (const [lo, hi] of [[-10, 200], [0, 200], [-200, 0], [-200, -100], [-129, -100], [-128, 127]]) {
    const offset = lo < 0 ? -lo : 0;
    const bits = Math.max(1, (hi + offset).toString(2).length);
    const n = hi - lo + 1;
    const heap = Uint16Array.from({ length: n }, (_, i) => lo + i + offset);
    const got = end(begin({ width: n, height: 1, bits: 8, planes: [{ heap, offset: 0, stride: n }] }, { bits, depth: 8, signed: true, offset }));
    const out = got.info.bitsPerSample > 8 ? new Int16Array(got.pixels) : new Int8Array(got.pixels);
    let bad = got.range.min !== lo || got.range.max !== hi;
    for (let i = 0; i < n && !bad; i++) bad = out[i] !== lo + i;
    check(!bad, `signed range: ${lo}…${hi} is every value back`);
  }
}

/** A one-plane frame is read only from a `mono_chrome` stream, its chroma unchecked; a 4:2:0 stream without `mono_chrome` is refused by name, its planes never copied. */
{
  const { PROBES } = await import("./av1-probe.js");
  const { sequence } = await import("./av1-payload.js");
  const mono = Uint8Array.from(atob(PROBES.g8.unit), (c) => c.charCodeAt(0));
  const colour = Uint8Array.from("0a1a008707038181c04060e030301808041c0206010102aff78a3401".match(/../g), (x) => parseInt(x, 16));
  check(sequence(mono).mono === 1 && sequence(colour).mono === 0, "chroma: the g8 probe is mono_chrome, the 4:2:0 header is not");
  const [w, h] = [4, 2];
  let copies = 0;
  globalThis.EncodedVideoChunk = class { constructor(c) { Object.assign(this, c); } };
  globalThis.VideoDecoder = class {
    constructor({ output }) { this.output = output; this.state = "unconfigured"; }
    configure() { this.state = "configured"; }
    async flush() {}
    close() { this.state = "closed"; }
    decode(chunk) {
      const c = (w >> 1) * (h >> 1);
      this.output({ format: "I420", timestamp: chunk.timestamp, visibleRect: { width: w, height: h }, close() {},
        allocationSize: () => w * h + 2 * c,
        copyTo: async (buf) => {
          copies++;
          const px = new Uint8Array(buf);
          for (let i = 0; i < w * h; i++) px[i] = i;
          px.fill(129, w * h);
          return [{ offset: 0, stride: w }, { offset: w * h, stride: w >> 1 }, { offset: w * h + c, stride: w >> 1 }];
        } });
    }
  };
  const wc = await import("./av1-webcodecs.js?chroma");
  await wc.init({});
  const read = (unit) => wc.picture(unit, { key: true, index: 0 }).then((p) => `grey ${p.planes[0].heap[w + 1]}`, (e) => e.message);
  const got = await read(mono);
  check(got === "grey 5" && copies === 1, `chroma: mono_chrome with a tinted chroma sample is read, its chroma unchecked (${got})`);
  const refused = await read(colour);
  check(/4:2:0 without mono_chrome/.test(refused) && copies === 1, `chroma: a 4:2:0 stream without mono_chrome is refused by name, nothing copied (${refused})`);
  delete globalThis.VideoDecoder;
  delete globalThis.EncodedVideoChunk;
}

/**
 * The codecs string is the one ffmpeg 6.1.1's trace_headers and ffprobe read from the same sequence header
 * (lab/av1/exact/codec-string): reduced still-picture headers as ingest writes them, and full ones with timing info, a
 * decoder model, frame ids, High tier and nine operating points, the first point's level taken.
 */
{
  const { codecString, sequence } = await import("./av1-payload.js");
  const hex = (h) => Uint8Array.from(h.match(/../g), (x) => parseInt(x, 16));
  const cases = [
    ["0a05180cfffb44", "av01.0.00M.08.1.110.02.02.02.0", "8-bit grey, reduced"],
    ["0a05180cfffbc4", "av01.0.00M.10.1.110.02.02.02.0", "10-bit grey, reduced"],
    ["0a08380cfffb40434008", "av01.1.00M.08.0.000.01.13.00.1", "8-bit 4:4:4 sRGB identity, reduced"],
    ["0a08380cfffbc0434008", "av01.1.00M.10.0.000.01.13.00.1", "10-bit 4:4:4 sRGB identity, reduced"],
    ["0a0a00000002aff79b5f3c40", "av01.0.00M.10.1.110.02.02.02.0", "10-bit grey, a group's full header"],
    ["0a1d040000000400000065780000000a5300004dafc8afc85d57fbcdaf9e20", "av01.0.19M.10.1.110.02.02.02.0", "timing info and a decoder model, level 6.3"],
    ["0a1d040000000400000065780000000a5300004fafc8afc85d57fbcdaf9e20", "av01.0.19H.10.1.110.02.02.02.0", "the same at High tier"],
    ["0a1a008707038181c04060e030301808041c0206010102aff78a3401", "av01.0.00M.08.0.110.02.02.02.0", "4:2:0, nine operating points"],
    ["0a1a0087072b8181c04060e030301808041c0206010102aff78a3401", "av01.0.05M.08.0.110.02.02.02.0", "the same, the first point's level edited to 3.1"],
    ["0a0a0000004557fbcdaf9e20", "av01.0.08H.10.1.110.02.02.02.0", "High tier at level 4.0, the lowest that codes a tier"],
    ["0a0b00000002aff7f036be7880", "av01.0.00M.10.1.110.02.02.02.0", "frame ids present (error resilient)"],
  ];
  for (const [h, want, what] of cases) {
    const got = codecString(sequence(hex(h)));
    check(got === want, `codec string: ${what} is ${want} (${got})`);
  }
  const golden12 = golden("plain", "g12").subarray(20);
  check(codecString(sequence(golden12)) === "av01.2.00M.12.1.110.02.02.02.0", "codec string: 12-bit grey is Professional profile");
  const cut = (() => {
    try {
      return sequence(hex("12000a0a0000"));
    } catch (e) {
      return e.message;
    }
  })();
  check(/sequence header cut/.test(cut), `codec string: a cut sequence header is refused by name (${cut})`);
  check(sequence(hex("12003200")) === null, "codec string: a unit with no sequence header has none");
}

/** The decoder chosen per payload: WebCodecs where its probe of the payload's depth passed; lossless AV1 reaches no decoder. */
{
  const calls = [];
  let [depth, planes] = [8, 1];
  const pic = (bits, n) => ({ width: 1, height: 1, bits, planes: Array.from({ length: n }, () => ({ heap: Uint16Array.of(7), offset: 0, stride: 1 })) });
  let probeOk = true;
  let wcFails = false;
  // The first failure is init's own load, which no payload waits on.
  let importFails = 2;
  const stubs = {
    "./av1-webcodecs.js": {
      init: async () => {},
      probe: async (layout) => (calls.push(`probe ${layout}`), probeOk),
      picture: async () => {
        calls.push("webcodecs");
        if (wcFails) throw new Error("undecodable: closed");
        return pic(depth, planes);
      },
    },
    "./av1-dav1d.js": { init: async () => {}, picture: () => (calls.push("dav1d"), pic(depth, planes)) },
  };
  const load = async (path) => {
    if (path === "./av1-dav1d.js" && importFails-- > 0) throw new Error("import failed");
    return stubs[path];
  };
  const av1 = await import("./av1.js?choice");
  await av1.init({}, load);
  const take = async (what, rep, name, d, p, want, outcome = "decoded") => {
    [depth, planes] = [d, p];
    calls.length = 0;
    const got = await refusal(av1.decodeFrame, golden(rep, name));
    check(calls.join() === want && got.startsWith(outcome), `choice: ${what} (${calls.join()}; ${got.slice(0, 40)})`);
  };
  globalThis.VideoDecoder = class {};
  await take("a 10-bit grey payload goes to WebCodecs", "plain", "g10", 10, 1, "probe g10,webcodecs");
  probeOk = false;
  await take("a failed probe sends the payload to dav1d, whose failed import fails it", "plain", "g8", 8, 1, "probe g8", "import failed");
  await take("and the import is tried again on the next payload", "plain", "g8", 8, 1, "probe g8,dav1d");
  probeOk = true;
  wcFails = true;
  await take("WebCodecs failing falls back to dav1d", "plain", "g8", 8, 1, "probe g8,webcodecs,dav1d");
  wcFails = false;
  await take("a 12-bit payload reaches no decoder", "plain", "g12", 12, 1, "", "undecodable: av1 payload: depth 12: lossless AV1");
  await take("a split payload reaches no decoder", "optimized", "g12", 10, 1, "", "undecodable: av1 payload: split 2: lossless AV1");
  await take("an rct payload reaches no decoder", "optimized", "c8", 10, 3, "", "undecodable: av1 payload: rct: lossless AV1");
  await take("a plain colour payload's three planes are refused from either decoder", "plain", "c8", 8, 3, "probe g8,webcodecs,dav1d", "undecodable: av1 payload: three planes: lossless AV1 colour");
  // The second decode after a digest mismatch takes another route, or none: docs/adr/exactness-in-production.md §2
  const again = async (what, name, d, avoid, want, outcome, unit = { key: true }) => {
    [depth, planes] = [d, 1];
    calls.length = 0;
    const got = await av1.decodeFrame(golden("plain", name), unit, avoid).then((r) => r.route, (e) => String(e.message));
    check(calls.join() === want && got.startsWith(outcome), `second decode: ${what} (${calls.join()}; ${got.slice(0, 40)})`);
  };
  await again("a first decode names WebCodecs as its route", "g10", 10, undefined, "probe g10,webcodecs", "av1-webcodecs");
  await again("after WebCodecs, dav1d", "g10", 10, "av1-webcodecs", "dav1d", "av1-dav1d");
  await again("after dav1d, WebCodecs", "g10", 10, "av1-dav1d", "probe g10,webcodecs", "av1-webcodecs");
  wcFails = true;
  await again("after dav1d, a failing WebCodecs is not dav1d again", "g10", 10, "av1-dav1d", "probe g10,webcodecs", "undecodable");
  wcFails = false;
  await again("inside a group, none", "g10", 10, "av1-webcodecs", "", "a frame inside a group", { key: false });
  delete globalThis.VideoDecoder;
  await take("no VideoDecoder, no WebCodecs", "plain", "g10", 10, 1, "dav1d");
}

/** A frame WebCodecs fails or cannot take goes to dav1d, the reason named on the frame. */
{
  const calls = [];
  let [depth, wcFails, probeOk] = [10, false, true];
  const pic = () => ({ width: 1, height: 1, bits: depth, planes: [{ heap: Uint16Array.of(7), offset: 0, stride: 1 }] });
  const stubs = {
    "./av1-webcodecs.js": {
      init: async () => {},
      probe: async (layout) => (calls.push(`probe ${layout}`), probeOk),
      picture: async () => {
        calls.push("webcodecs");
        if (wcFails) throw new Error("undecodable: not a key frame");
        return pic();
      },
    },
    "./av1-dav1d.js": { init: async () => {}, picture: () => (calls.push("dav1d"), pic()) },
  };
  globalThis.VideoDecoder = class {};
  const make = async (tag) => {
    const av1 = await import(`./av1.js?route-${tag}`);
    await av1.init({}, async (path) => stubs[path]);
    return av1;
  };
  const take = async (av1, what, name, d, want, route, why) => {
    depth = d;
    calls.length = 0;
    const f = await av1.decodeFrame(golden("plain", name)).catch((e) => ({ route: e.message }));
    check(calls.join() === want && f.route === route && why.test(f.refusal ?? ""), `route: ${what} (${calls.join()}; ${f.route}; ${f.refusal})`);
  };
  const taken = await make("taken");
  await take(taken, "a 10-bit frame takes WebCodecs after its probe", "g10", 10, "probe g10,webcodecs", "av1-webcodecs", /^$/);
  wcFails = true;
  const refused = await make("refused");
  await take(refused, "a 10-bit frame WebCodecs fails goes to dav1d, the failure named", "g10", 10, "probe g10,webcodecs,dav1d", "av1-dav1d", /not a key frame/);
  wcFails = false;
  await take(refused, "the next 10-bit frame WebCodecs decodes stays there: a failure is the frame's own", "g10", 10, "probe g10,webcodecs", "av1-webcodecs", /^$/);
  depth = 10;
  await refused.decodeFrame(golden("plain", "g10"));
  calls.length = 0;
  const inGroup = await refused.decodeFrame(golden("plain", "g10"), { key: false, index: 1 });
  check(calls.join() === "probe g10,webcodecs" && inGroup.route === "av1-webcodecs" && inGroup.refusal === undefined,
    `route: a frame inside a group WebCodecs decodes never reaches dav1d (${calls.join()}; ${inGroup.route})`);
  wcFails = true;
  probeOk = false;
  await take(refused, "a 10-bit frame whose probe failed goes to dav1d, the probe named", "g10", 10, "probe g10,dav1d", "av1-dav1d", /g10 probe failed/);
  delete globalThis.VideoDecoder;
  await take(await make("none"), "without VideoDecoder, dav1d, and that named", "g10", 10, "dav1d", "av1-dav1d", /no VideoDecoder/);
}

/** The lab's `refuseWebCodecs` sends a ≤ 10-bit frame WebCodecs would decode to dav1d, the lever named as the refusal; without it, WebCodecs. */
{
  const calls = [];
  const pic = () => ({ width: 1, height: 1, bits: 10, planes: [{ heap: Uint16Array.of(7), offset: 0, stride: 1 }] });
  const stubs = {
    "./av1-webcodecs.js": { init: async () => {}, probe: async () => true, picture: async () => (calls.push("webcodecs"), pic()) },
    "./av1-dav1d.js": { init: async () => {}, picture: () => (calls.push("dav1d"), pic()) },
  };
  globalThis.VideoDecoder = class {};
  for (const refuseWebCodecs of [true, false]) {
    const av1 = await import(`./av1.js?refuse-${refuseWebCodecs}`);
    await av1.init({ refuseWebCodecs }, async (path) => stubs[path]);
    calls.length = 0;
    const f = await av1.decodeFrame(golden("plain", "g10"));
    check(refuseWebCodecs ? calls.join() === "dav1d" && f.route === "av1-dav1d" && /refuseWebCodecs/.test(f.refusal) : calls.join() === "webcodecs" && f.route === "av1-webcodecs",
      `refuseWebCodecs ${refuseWebCodecs}: ${calls.join()}; ${f.route}; ${f.refusal}`);
  }
  delete globalThis.VideoDecoder;
}

/** Init starts fetching every decoder the payload could need, so none waits for the first payload to land; a failure there costs no payload. */
{
  const asked = [];
  const fetched = [];
  const realFetch = globalThis.fetch;
  globalThis.fetch = async (url) => (fetched.push(url), new Response(new Uint8Array(1)));
  let fail = true;
  const load = async (path) => {
    asked.push(path);
    if (fail) throw new Error("import failed");
    return { init: async () => {}, probe: async () => true, picture: async () => ({ width: 1, height: 1, bits: 8, planes: [{ heap: Uint8Array.of(7), offset: 0, stride: 1 }] }) };
  };
  globalThis.VideoDecoder = class {};
  const av1 = await import("./av1.js?warm");
  await av1.init({ glue: "/g.js", wasm: "/g.wasm" }, load);
  check(asked.join() === "./av1-webcodecs.js,./av1-dav1d.js", `warm: init imports both decoders before any payload (${asked.join()})`);
  check(fetched.join() === "/g.js,/g.wasm", `warm: init fetches dav1d's glue and WASM before any payload (${fetched.join()})`);
  globalThis.fetch = realFetch;
  await new Promise((r) => setTimeout(r));
  fail = false;
  const got = await refusal(av1.decodeFrame, golden("plain", "g8"));
  check(got === "decoded" && asked.length === 3, `warm: a load that failed at init is tried again by the payload (${got}, ${asked.length} loads)`);
  delete globalThis.VideoDecoder;
  const none = await import("./av1.js?warm-none");
  asked.length = 0;
  await none.init({}, load);
  check(asked.join() === "./av1-dav1d.js", `warm: without VideoDecoder only dav1d is imported (${asked.join()})`);
}

/** With the series' layouts named, init fetches dav1d only when WebCodecs may refuse one: no VideoDecoder, the lab's refusal, a failed load or a failed probe. */
{
  const realFetch = globalThis.fetch;
  const pic = { width: 1, height: 1, bits: 8, planes: [{ heap: Uint8Array.of(7), offset: 0, stride: 1 }] };
  const cases = [
    ["every probe passes", { decoder: true, probe: true }, false],
    ["a probe fails", { decoder: true, probe: false }, true],
    ["no VideoDecoder", { decoder: false, probe: true }, true],
    ["the lab refuses WebCodecs", { decoder: true, probe: true, refuseWebCodecs: true }, true],
    ["WebCodecs' module fails to load", { decoder: true, probe: true, broken: true }, true],
  ];
  for (const [name, c, wanted] of cases) {
    const asked = [];
    const fetched = [];
    const probed = [];
    globalThis.fetch = async (url) => (fetched.push(url), new Response(new Uint8Array(1)));
    const load = async (path) => {
      asked.push(path);
      if (path === "./av1-webcodecs.js" && c.broken) throw new Error("import failed");
      return { init: async () => {}, probe: async (layout) => (probed.push(layout), c.probe), picture: path === "./av1-dav1d.js" ? () => pic : async () => pic };
    };
    if (c.decoder) globalThis.VideoDecoder = class {};
    const av1 = await import(`./av1.js?on-need-${cases.findIndex((k) => k[0] === name)}`);
    await av1.init({ glue: "/g.js", wasm: "/g.wasm", layouts: ["g8"], refuseWebCodecs: c.refuseWebCodecs }, load);
    await new Promise((r) => setTimeout(r, 10));
    const got = asked.includes("./av1-dav1d.js") && fetched.join() === "/g.js,/g.wasm";
    const none = !asked.includes("./av1-dav1d.js") && fetched.length === 0;
    check(wanted ? got : none, `on need, ${name}: dav1d ${wanted ? "fetched" : "not fetched"} at init (imports ${asked.join()}; fetches ${fetched.join()})`);
    if (c.decoder && !c.refuseWebCodecs && !c.broken) check(probed[0] === "g8", `on need, ${name}: the series' layout probed by name (${JSON.stringify(probed[0])})`);
    const f = await av1.decodeFrame(golden("plain", "g8"));
    check(f.route === (wanted ? "av1-dav1d" : "av1-webcodecs"), `on need, ${name}: the first payload decodes on ${f.route}`);
    delete globalThis.VideoDecoder;
  }
  globalThis.fetch = realFetch;
}

/**
 * Golden payloads of the view's forms decode to their sources' samples; the lab's lossless forms, a 4:2:0 or 4:4:4
 * stream, a 4:2:0 grey one with mid-grey chroma among them, and a scalable unit are refused by name.
 */
if (!existsSync(`${OUT}/dav1d.js`)) console.log(`SKIPPED: golden payloads — no ${OUT} (client/decode/wasm/build/build.sh)`);
else {
  const av1 = await import("./av1.js?golden");
  await av1.init({ glue: `${OUT}/dav1d.js`, wasm: `${OUT}/dav1d.wasm`, dir: OUT });
  for (const [rep, name, shape] of [["plain", "g8", "1x8"], ["plain", "g9", "1x9"], ["plain", "g10", "1x10"], ["optimized", "g8", "1x8"], ["optimized", "g9", "1x9"]]) {
    const want = readFileSync(`${PAYLOADS}/${rep}/${name}.sha256`, "utf8").trim();
    const f = await av1.decodeFrame(golden(rep, name)).catch((e) => ({ error: e.message }));
    check(f.pixels && sha(f.pixels) === want, `golden: ${rep} ${name} decodes to its source (${f.error ?? sha(f.pixels).slice(0, 12)})`);
    const got = f.info && `${f.info.componentCount}x${f.info.bitsPerSample}${f.info.isSigned ? "s" : ""}`;
    check(got === shape, `golden: ${rep} ${name} says what it is (${got}, want ${shape})`);
  }
  const decode = (b) => av1.decodeFrame(b);
  const bare = (file) => {
    const unit = readFileSync(`${ROOT}client/contract/av1/${file}`);
    return Uint8Array.from([...u32(golden("plain", "g8").subarray(0, 20), 16, unit.length), ...unit]);
  };
  const streamCases = [
    [edit(edit(golden("plain", "g8"), 1, 10), 2, 10), /stream 8-bit, header says 10/, "a stream of another depth"],
    [edit(golden("plain", "c8"), 4, 1), /three planes: lossless AV1 colour, decoded in the lab only/, "a three-plane stream"],
    [bare("grey420.av1"), /layout 1, not grey 4:0:0/, "a 4:2:0 grey stream with mid-grey chroma"],
    [bare("yuv420.av1"), /layout 1, not grey 4:0:0/, "a 4:2:0 colour stream"],
    [bare("yuv444.av1"), /three planes: lossless AV1 colour/, "a 4:4:4 colour stream"],
  ];
  for (const [bytes, want, what] of streamCases) {
    const got = await refusal(decode, bytes);
    check(want.test(got), `stream: ${what} is refused by name (${got})`);
  }
  const scalable = readFileSync(`${ROOT}client/contract/av1/scalable/l2g1/001.av1`);
  const layered = await refusal(decode, Uint8Array.from([...u32(golden("plain", "g10").subarray(0, 20), 16, scalable.length), ...scalable]));
  check(/a unit with 2 spatial layers/.test(layered), `stream: a unit with spatial layers is refused by name, its base never returned (${layered})`);
  check(sha((await av1.decodeFrame(golden("plain", "g10"))).pixels) === readFileSync(`${PAYLOADS}/plain/g10.sha256`, "utf8").trim(),
    "stream: the decoder that refused them still decodes the next payload exactly");
}

/**
 * The native pack places every unsigned frame with no offset, sample for sample and its range, at 8 and 10 bits, a plane
 * with a stride wider than the picture and an offset into its heap, by a native copy a row; a signed or offset frame is
 * placed sample by sample, with no native copy, to the same reference.
 */
{
  const { begin, end } = await import("./av1-frame.js");
  const cells = [];
  for (const [bits, signed, unsignedOffset] of [[8, false, 0], [10, false, 0], [10, true, 0], [10, false, 4]]) {
    const [w, h, stride, at] = [7, 5, 9, 3];
    const Heap = bits > 8 ? Uint16Array : Uint8Array;
    const heap = new Heap(at + stride * h);
    for (let i = 0; i < heap.length; i++) heap[i] = (i * 37 + 11) % (1 << bits);
    const offset = signed ? 1 << (bits - 1) : unsignedOffset;
    const payload = { bits, depth: bits, signed, offset };
    const pic = { width: w, height: h, bits, planes: [{ heap, offset: at, stride }] };
    let copies = 0;
    heap.subarray = (...a) => (copies++, Heap.prototype.subarray.apply(heap, a));
    const r = end(begin(pic, payload));
    const want = Array.from({ length: w * h }, (_, i) => heap[at + Math.floor(i / w) * stride + (i % w)] - offset);
    const Out = bits > 8 ? (signed ? Int16Array : Uint16Array) : Uint8Array;
    const got = Array.from(new Out(r.pixels));
    const native = !signed && !unsignedOffset;
    cells.push(JSON.stringify(got) === JSON.stringify(want) && r.range.min === Math.min(...want) && r.range.max === Math.max(...want) && copies === (native ? h : 0));
  }
  check(cells.every(Boolean), `native pack: every sample and the range as the reference gives them, a native copy a row only where it applies (${cells})`);
}

/**
 * Every frame reads back its own samples through sizes and depths that change, into a copy buffer new every frame; a buffer a
 * picture still views is never written.
 */
{
  const { PROBES } = await import("./av1-probe.js");
  const unit = (layout) => Uint8Array.from(atob(PROBES[layout].unit), (c) => c.charCodeAt(0));
  let shape = null;
  const into = [];
  globalThis.EncodedVideoChunk = class { constructor(c) { Object.assign(this, c); } };
  globalThis.VideoDecoder = class {
    constructor({ output }) { this.output = output; this.state = "unconfigured"; }
    configure() { this.state = "configured"; }
    async flush() {}
    close() { this.state = "closed"; }
    decode(chunk) {
      const { w, h, bits, seed } = shape;
      const bytes = bits > 8 ? 2 : 1;
      const c = ((w + 1) >> 1) * ((h + 1) >> 1);
      const size = (w * h + 2 * c) * bytes;
      this.output({ format: bits > 8 ? "I420P10" : "I420", timestamp: chunk.timestamp, visibleRect: { width: w, height: h }, close() {},
        allocationSize: () => size,
        copyTo: async (buf) => {
          // WebCodecs copyTo(): "If destination.byteLength is less than combinedLayout’s allocationSize, return a promise rejected with a TypeError."
          if (buf.byteLength < size) throw new TypeError("destination too small");
          into.push(buf);
          const px = new (bits > 8 ? Uint16Array : Uint8Array)(buf, 0, size / bytes);
          for (let i = 0; i < w * h; i++) px[i] = (seed + i * 7) % (1 << bits);
          px.fill(1 << (bits - 1), w * h, w * h + 2 * c);
          return [{ offset: 0, stride: w * bytes }, { offset: w * h * bytes, stride: ((w + 1) >> 1) * bytes }, { offset: (w * h + c) * bytes, stride: ((w + 1) >> 1) * bytes }];
        } });
    }
  };
  const samples = (p) => Array.from({ length: p.width * p.height }, (_, i) => p.planes[0].heap[p.planes[0].offset + Math.floor(i / p.width) * p.planes[0].stride + (i % p.width)]);
  const want = ({ w, h, bits, seed }) => Array.from({ length: w * h }, (_, i) => (seed + i * 7) % (1 << bits));
  const shapes = [{ w: 6, h: 4, bits: 8, seed: 1 }, { w: 9, h: 7, bits: 8, seed: 2 }, { w: 5, h: 3, bits: 8, seed: 3 }, { w: 4, h: 2, bits: 10, seed: 4 }, { w: 6, h: 4, bits: 10, seed: 5 }];
  const wc = await import("./av1-webcodecs.js?fresh");
  await wc.init({});
  const reads = [];
  for (const s of shapes) {
    shape = s;
    const layout = s.bits > 8 ? "g10" : "g8";
    const p = await wc.picture(unit(layout), { key: true, index: 0 }).then((pic) => pic, (e) => e);
    reads.push(p instanceof Error ? p.message : JSON.stringify(samples(p)) === JSON.stringify(want(s)) && p.bits === s.bits);
  }
  check(reads.every((r) => r === true), `every frame reads back its own samples through a smaller, larger, odd-sized and 10-bit frame (${reads})`);
  const same = into.map((b, i) => i > 0 && b === into[i - 1]).join();
  check(same === "false,false,false,false,false", `the copy buffer new every frame (${same})`);
  into.length = 0;
  shape = shapes[0];
  const held = await wc.picture(unit("g8"), { key: true, index: 0 });
  shape = { ...shapes[0], seed: 9 };
  await wc.picture(unit("g8"), { key: true, index: 0 });
  check(into[0] !== into[1] && JSON.stringify(samples(held)) === JSON.stringify(want(shapes[0])), "a picture still viewed keeps its samples, the next frame copied elsewhere");
  delete globalThis.VideoDecoder;
  delete globalThis.EncodedVideoChunk;
}

/**
 * Inside a group the next unit goes to WebCodecs once the frame before it is out, while that frame is still read back,
 * with one frame in flight: a third unit waits for the first's read, a keyframe for its group's last; frames come back
 * in order, each its own samples.
 */
const overlapWorld = () => {
  const { PROBES } = globalThis.__probes;
  const unit = (layout) => Uint8Array.from(atob(PROBES[layout].unit), (c) => c.charCodeAt(0));
  const [w, h] = [2, 2];
  const w0 = { decoded: [], gates: [], fail: new Set() };
  globalThis.EncodedVideoChunk = class { constructor(c) { Object.assign(this, c); } };
  globalThis.VideoDecoder = class {
    constructor({ output }) { this.output = output; this.state = "unconfigured"; }
    configure() { this.state = "configured"; }
    async flush() {}
    close() { this.state = "closed"; }
    decode(chunk) {
      const k = w0.decoded.length;
      w0.decoded.push(chunk.timestamp);
      let open;
      w0.gates[k] = new Promise((r) => (open = r));
      w0.gates[k].open = open;
      setTimeout(() => this.output({ format: "I420", timestamp: chunk.timestamp, visibleRect: { width: w, height: h }, close() {},
        allocationSize: () => w * h + 2,
        copyTo: async (buf) => {
          await w0.gates[k];
          if (w0.fail.has(k)) throw new Error(`copy ${k} failed`);
          const px = new Uint8Array(buf);
          px.fill(k, 0, w * h);
          px.fill(128, w * h);
          return [{ offset: 0, stride: w }, { offset: w * h, stride: 1 }, { offset: w * h + 1, stride: 1 }];
        } }), 1);
    }
  };
  return { ...w0, key: unit("g8"), delta: new Uint8Array(8) };
};
const watchdog = setTimeout(() => {
  console.error("FAIL overlap: a unit never settled");
  process.exit(1);
}, 10000);
{
  globalThis.__probes = await import("./av1-probe.js");
  const world = overlapWorld();
  const wc = await import("./av1-webcodecs.js?overlap");
  await wc.init({ groupLength: 4 });
  const settle = () => new Promise((r) => setTimeout(r, 20));
  const outs = [];
  const ask = (i) => {
    let said;
    outs[i] = new Promise((r) => (said = r));
    return wc.picture(i % 4 ? world.delta : world.key, { key: i % 4 === 0, index: i }, said).then((p) => p.planes[0].heap[0]);
  };
  const p0 = ask(0);
  await outs[0];
  const p1 = ask(1);
  const p2 = ask(2);
  await settle();
  check(world.decoded.length === 2, `overlap: unit 1 is sent while frame 0 is read back, unit 2 not yet (${world.decoded.length} sent)`);
  world.gates[0].open();
  check((await p0) === 0, "overlap: frame 0 reads back its own samples");
  await settle();
  check(world.decoded.length === 3, `overlap: unit 2 is sent once frame 0 is read and frame 1 is out (${world.decoded.length} sent)`);
  const p3 = ask(3);
  const p4 = ask(4);
  world.gates[1].open();
  world.gates[2].open();
  await settle();
  check(world.decoded.length === 4, `overlap: the next group's keyframe waits for its group's last frame (${world.decoded.length} sent)`);
  world.gates[3].open();
  await settle();
  world.gates[4].open();
  const got = await Promise.all([p1, p2, p3, p4]);
  check(got.join() === "1,2,3,4" && world.decoded.length === 5, `overlap: frames 1-4 come back in order, each its own (${got})`);
  const p5 = ask(5);
  await outs[5];
  const jump = wc.picture(world.key, { key: true, index: 16 }).then((p) => p.planes[0].heap[0]);
  await settle();
  check(world.decoded.length === 6, `overlap: a keyframe after a unit inside a group waits for that unit's read (${world.decoded.length} sent)`);
  world.gates[5].open();
  await settle();
  world.gates[6]?.open();
  check((await p5) === 5 && (await jump) === 6, "overlap: then the jump's keyframe decodes");
  delete globalThis.VideoDecoder;
  delete globalThis.EncodedVideoChunk;
}

/** A unit whose frame fails its read after the next unit was sent fails, and so does every unit after it in its group, by name; the next group decodes. */
{
  const world = overlapWorld();
  const wc = await import("./av1-webcodecs.js?overlap-fail");
  await wc.init({ groupLength: 4 });
  world.fail.add(1);
  const why = (i) => wc.picture(i % 4 ? world.delta : world.key, { key: i % 4 === 0, index: i }).then((p) => `frame ${p.planes[0].heap[0]}`, (e) => e.message);
  const got = [0, 1, 2, 3, 4].map(why);
  for (let k = 0; k < 6; k++) {
    await new Promise((r) => setTimeout(r, 10));
    world.gates.forEach((g) => g.open());
  }
  const [f0, f1, f2, f3, f4] = await Promise.all(got);
  check(f0 === "frame 0" && /copy 1 failed/.test(f1), `overlap: frame 1 fails its own read (${f0}; ${f1})`);
  check(world.decoded.length === 4, `overlap: unit 2 had been sent before frame 1 failed, unit 3 never (${world.decoded.length} sent)`);
  check(f2 === "undecodable: frame 1 was not decoded before it here" && f3 === "undecodable: frame 2 was not decoded before it here",
    `overlap: the frames after it in its group fail by name (${f2}; ${f3})`);
  check(f4 === "frame 3", `overlap: the next group decodes, the fourth unit sent (${f4})`);
  delete globalThis.VideoDecoder;
  delete globalThis.EncodedVideoChunk;
}
clearTimeout(watchdog);
/** av1.js hands WebCodecs the caller's `out()`. */
{
  const seen = [];
  const stub = {
    init: async () => {},
    probe: async () => true,
    picture: async (bytes, unit, out) => (seen.push(typeof out), { width: 1, height: 1, bits: 10, planes: [{ heap: Uint16Array.of(7), offset: 0, stride: 1 }] }),
  };
  const av1 = await import("./av1.js?out");
  await av1.init({}, async (path) => (path === "./av1-webcodecs.js" ? stub : { init: async () => {} }));
  globalThis.VideoDecoder = class {};
  await av1.decodeFrame(golden("plain", "g10"), { key: true, index: 0 }, undefined, () => {});
  check(seen.join() === "function", `out: the unit's decoder is handed out() (${seen})`);
  delete globalThis.VideoDecoder;
}

console.log(failed ? `${failed} of ${failed + passed} failed` : `av1 payload reader: ${passed} ok`);
process.exit(failed ? 1 : 0);
