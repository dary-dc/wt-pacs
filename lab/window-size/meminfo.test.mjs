// node lab/window-size/meminfo.test.mjs — the renderer's PSS and RSS are its own lines, in the "by process" sections only.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { byPid } from "./meminfo.mjs";

const fixture = (name) => readFileSync(new URL(`./fixtures/${name}`, import.meta.url), "utf8");

/** Android without an RSS section: the visit's PSS, not the largest renderer's (pid 23456) nor an OOM section's; no RSS. */
assert.deepEqual(byPid(fixture("meminfo-pss-only.txt"), 12345), { pssKb: 401200, rssKb: null });

/** Android printing RSS first: PSS from its own section, RSS from its own, the swap suffix ignored. */
assert.deepEqual(byPid(fixture("meminfo-rss-first.txt"), 12345), { pssKb: 401200, rssKb: 655432 });

/** A pid that is a prefix of another's (1234, 12345, 12346) reads its own line. */
assert.deepEqual(byPid(fixture("meminfo-rss-first.txt"), 1234), { pssKb: 210000, rssKb: 350000 });

/** A process the RSS section omits has no RSS, not the PSS section's number read as one. */
assert.deepEqual(byPid(fixture("meminfo-rss-first.txt"), 12346), { pssKb: 52000, rssKb: null });

/** A pid no longer listed (the renderer gone) reads nothing, not another's. */
assert.deepEqual(byPid(fixture("meminfo-rss-first.txt"), 999), { pssKb: null, rssKb: null });

console.log("meminfo: 5 of 5");
