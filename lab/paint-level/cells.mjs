/** The painter suite's frames and cells for the probe page: client/paint/frames/ and lab/paint-level/cells.json. */
import fs from "node:fs";
import path from "node:path";
import { SETS, cells, make } from "../../client/paint/cells.mjs";

const HERE = path.dirname(new URL(import.meta.url).pathname);
const out = [];
for (const name of ["grey8", "rgb8", "u16", "ct12s"]) out.push(...cells(name, SETS[name], make(name, SETS[name])));
fs.writeFileSync(path.join(HERE, "cells.json"), JSON.stringify(out));
console.log(`${out.length} cells`);
