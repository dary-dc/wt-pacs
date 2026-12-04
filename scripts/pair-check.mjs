// node scripts/pair-check.mjs DIR — every <id>.sbnd of DIR with its <id>.metadata.json, as scripts/demo-series.sh leaves
// them: one line "<id> refused: why" for a bundle that is not its metadata's series, or an AV1 view whose pair the page
// would refuse; exit 1 if any. docs/client/evidence/pair-check-place.md
import { closeSync, existsSync, openSync, readdirSync, readFileSync, readSync } from "node:fs";
import path from "node:path";
import { checkPair, pairOf } from "../client/viewer/pair.js";

/** What names a series' frames: a bundle whose own metadata differs here is another series' (a level series' frameCount may). */
const NAMING = ["sourceFingerprint", "codec", "lossy", "exactSeries"];

/** The metadata a bundle carries: common/series-bundle/src/format.rs. */
function ownMetadata(file) {
  const fd = openSync(file, "r");
  try {
    const head = Buffer.alloc(16);
    readSync(fd, head, 0, 16, 0);
    if (head.toString("latin1", 0, 4) !== "SBND") throw new Error("is not a series bundle");
    const meta = Buffer.alloc(head.readUInt32LE(8));
    readSync(fd, meta, 0, meta.length, 16 + 12 * head.readUInt32LE(12));
    return JSON.parse(meta.toString("utf8"));
  } finally {
    closeSync(fd);
  }
}

/** Each refusal of DIR, `{ id, why }`, in the ids' order. */
export function refusals(dir) {
  const metadataOf = (id) => JSON.parse(readFileSync(path.join(dir, `${id}.metadata.json`), "utf8"));
  const ids = readdirSync(dir).filter((f) => f.endsWith(".sbnd")).map((f) => f.slice(0, -5)).filter((id) => existsSync(path.join(dir, `${id}.metadata.json`))).sort();
  return ids.flatMap((id) => {
    try {
      const meta = metadataOf(id);
      const own = ownMetadata(path.join(dir, `${id}.sbnd`));
      const k = NAMING.find((k) => JSON.stringify(own[k]) !== JSON.stringify(meta[k]));
      if (k) throw new Error(`its bundle carries ${k} ${JSON.stringify(own[k])}, its metadata ${JSON.stringify(meta[k])}`);
      const exact = pairOf(meta)?.id;
      if (exact === undefined) return [];
      if (!ids.includes(exact)) throw new Error(`its exact series ${JSON.stringify(exact)} is not here`);
      checkPair(meta, metadataOf(exact));
      return [];
    } catch (e) {
      return [{ id, why: e.message }];
    }
  });
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const refused = refusals(process.argv[2]);
  for (const { id, why } of refused) console.log(`${id} refused: ${why}`);
  process.exit(refused.length ? 1 : 0);
}
