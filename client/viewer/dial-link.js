/** A dialling link: a link to an AV1 view that carries what the dial needs, so the page dials before its metadata lands. docs/client/evidence/open-dial-first.md */

/** The link's fields of the AV1 view `meta`, served by `port` on the page's own host. */
export function dialFields(meta, port) {
  const { q, g, depth, bitsStored } = meta.lossy;
  return {
    port: String(port),
    n: String(meta.frameCount),
    size: `${meta.width}x${meta.height}`,
    bits: String(meta.bitsStored),
    lossy: [q, g, depth, ...(bitsStored === undefined ? [] : [bitsStored])].join("."),
    fp: meta.sourceFingerprint,
    ...(typeof meta.exactSeries === "string" && { exact: meta.exactSeries }),
  };
}

/** A named series' segment under a static host's `/id/`: the id's bytes in hex, two digits a byte. docs/WIRE.md §Naming the series */
export const idSegment = (id) => [...new TextEncoder().encode(id)].map((b) => b.toString(16).padStart(2, "0")).join("");

const whole = (s) => (/^\d{1,9}$/.test(s ?? "") ? Number(s) : NaN);

/** A dialling link's metadata fields of series `id` and the URL its own host serves it at; null without them; partial or malformed, refused by name. */
export function dialOf(params, id, hostname) {
  const keys = ["port", "n", "size", "bits", "lossy", "fp"];
  const given = keys.filter((k) => params.has(k));
  if (!given.length) return null;
  const why = (k) => new Error(`refused: a dialling link's ${k} ${JSON.stringify(params.get(k))}`);
  if (given.length < keys.length) throw new Error(`refused: a dialling link without ${keys.filter((k) => !params.has(k)).join(", ")}`);
  if (id === null) throw new Error("refused: a dialling link names no ?series=");
  const port = whole(params.get("port"));
  const frameCount = whole(params.get("n"));
  const [width, height] = (params.get("size").match(/^(\d{1,6})x(\d{1,6})$/) ?? []).slice(1).map(Number);
  const bitsStored = whole(params.get("bits"));
  const lossy = params.get("lossy").split(".").map(whole);
  if (!(port >= 1 && port <= 65535)) throw why("port");
  if (!(frameCount >= 1)) throw why("n");
  if (!(width >= 1 && height >= 1)) throw why("size");
  if (!(bitsStored >= 1 && bitsStored <= 16)) throw why("bits");
  if (![3, 4].includes(lossy.length) || lossy.some(Number.isNaN)) throw why("lossy");
  if (!/^[0-9a-f]{16}$/.test(params.get("fp"))) throw why("fp");
  const [q, g, depth, cut] = lossy;
  return {
    url: href(`https://${hostname}:${port}/id/${idSegment(id)}`),
    meta: { frameCount, width, height, bitsStored, codec: "av1", lossy: { q, g, depth, ...(cut === undefined ? {} : { bitsStored: cut }) }, sourceFingerprint: params.get("fp"), exactSeries: params.get("exact") ?? undefined },
  };
}

/** Refuses a link that is not the series as served, dialled with `client`: docs/client/evidence/open-dial-first.md §1 lists each check. */
export function checkDial(dial, meta, { wt_url, cert_sha256, client: named }, client) {
  const again = "open the series from the list again";
  if (href(wt_url) !== href(dial.url)) throw new Error(`refused: the link dials ${dial.url}, the transport file names ${JSON.stringify(wt_url)}: ${again}`);
  if (cert_sha256) throw new Error(`refused: the link dials with no pinned certificate, the transport file pins one: ${again}`);
  if (named !== undefined && named !== client) throw new Error(`refused: the link dials with client ${client}, the transport file names ${JSON.stringify(named)}: ${again}`);
  const wrong = Object.keys(dial.meta).find((k) => canonical(dial.meta[k]) !== canonical(meta[k]));
  if (wrong) throw new Error(`refused: the link's ${wrong} ${JSON.stringify(dial.meta[wrong])} is not the metadata's ${JSON.stringify(meta[wrong])}: ${again}`);
}

/** The downloader's cache of the series at `url`, one for a link and a dialling link however each spells it; a series re-ingested under other metadata keeps nothing. client/transport/cache.js */
export function cacheOf(url, m) {
  return { key: new URL(url).href, identity: canonical([m.frameCount, m.digests ?? m.lossy, m.sourceFingerprint]) };
}

/** The URL as the browser dials it, so `host` and `host:443`, or a capital in the host, are the same; null where it is no URL. */
const href = (u) => (URL.canParse(u) ? new URL(u).href : null);

/** JSON whose objects' keys are in a fixed order, so two writers of the same fields compare equal. */
export const canonical = (v) => JSON.stringify(v, (_, x) => (x && typeof x === "object" && !Array.isArray(x) ? Object.fromEntries(Object.entries(x).sort()) : x));
