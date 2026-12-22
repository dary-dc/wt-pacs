// node client/viewer/viewer-names.test.mjs — the page's lab bindings are declared once in viewer.js, so no inner scope reads a product value under a lab name.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const source = readFileSync(new URL("./viewer.js", import.meta.url), "utf8")
  .replace(/\/\*[\s\S]*?\*\//g, "")
  .replace(/\/\/.*$/gm, "")
  .replace(/`(?:\\.|[^`\\])*`|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'/g, '""');

/** The names a declaration binds: plain, destructured (`a: b` binds b, `...r` binds r, defaults dropped), or a parameter list. */
function bound(pattern) {
  return pattern.replace(/=[^,}\]]*/g, "").split(/[,{}[\]()]/).map((part) => part.split(":").pop().replace("...", "").trim()).filter((n) => /^[A-Za-z_$][\w$]*$/.test(n));
}

/** Every binding of `name` in viewer.js: `const`/`let`/`var`, a function's or an arrow's parameters, a `for` or `catch` variable. */
function declarations(name) {
  const found = [];
  const forms = [
    /\b(?:const|let|var)\s+(\{[^=]*?\}|\[[^=]*?\]|[A-Za-z_$][\w$]*)/g,
    /\bfunction\s*\*?\s*[\w$]*\s*\(([^)]*)\)/g,
    /\(([^()]*)\)\s*=>/g,
    /\b([A-Za-z_$][\w$]*)\s*=>/g,
    /\bcatch\s*\(([^)]*)\)/g,
  ];
  for (const form of forms) for (const m of source.matchAll(form)) if (bound(m[1]).includes(name)) found.push(m[0]);
  return found;
}

/**
 * Claim: `levers`, `options` and `headTransport` are each bound once in viewer.js (`refuse` takes `hooks` as a parameter, being called before it exists). A second binding in an inner
 * scope (API-V0-D3-CONFIG's `const { refuseWebCodecs, ...levers } = options;` in `startOf`) made `levers.transport` read
 * `options.transport`, so a pair the lab pinned would follow a restarted server.
 */
for (const name of ["levers", "options", "headTransport"]) {
  const found = declarations(name);
  assert.equal(found.length, 1, `${name} bound ${found.length} times in viewer.js: ${found.join(" | ")}`);
}

/** Claim: the scan sees a shadow in each form the page uses, so a pass above is not the scan missing one. */
assert.deepEqual(bound("{ refuseWebCodecs, ...levers }"), ["refuseWebCodecs", "levers"]);
assert.deepEqual(bound("[levers, headTransport]"), ["levers", "headTransport"]);
assert.deepEqual(bound("{ a: hooks, b = 1 }"), ["hooks", "b"]);
assert.deepEqual(bound("{ a: { options } }"), ["options"]);
/** Claim: `connectExact` spreads `levers.exactOpts` last into the exact downloader's options, so `?exactOpts` reaches it over the page's own. */
const exactOpts = source.match(/async function connectExact\([^)]*\)\s*\{\s*const opts = \{([^{}]*)\};/)?.[1] ?? "";
assert.match(exactOpts, /\.\.\.levers\.exactOpts,?\s*$/, `connectExact's options: ${exactOpts}`);
console.log("viewer names: levers, options and headTransport bound once each; exactOpts spread last into connectExact's options");
