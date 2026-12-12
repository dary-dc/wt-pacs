/** The data usage presets, in order of data used: the only place that names one. docs/client/evidence/ask-model.md §14 */

/**
 * `decode`: frames of the order around the reader decoded and held, at most the memory window; `keepMs`: past them, ms
 * of the link's goodput fetched and kept coded, Infinity to the series' end. `says`: the setting's line.
 */
export const PRESETS = {
  "on-demand": { decode: 1, keepMs: 0, says: "On demand: only the frame you look at; each step waits on the link" },
  window: { decode: Infinity, keepMs: 0, says: "Window: the frames around you that fit in memory, ready to show" },
  "read-ahead": { decode: Infinity, keepMs: 10_000, says: "Read-ahead: also ten seconds of the link further on, kept on this device" },
  "whole-series": { decode: Infinity, keepMs: Infinity, says: "Whole series: every frame kept on this device; the most data" },
};
export const DEFAULT_PRESET = "window";
const STORED = "wt-pacs.data-usage";
/** The links of the lab's scripts, kept as aliases. */
const ALIASES = [["fill", "0", "on-demand"], ["window", "v0", "read-ahead"]];

/** The preset `?preset=` or an alias names, else the one chosen on this device, else the default; throws on a name it does not know. */
export function presetOf(q, storage = globalThis.localStorage) {
  const named = [...(q.has("preset") ? [q.get("preset")] : []), ...ALIASES.filter(([k, v]) => q.get(k) === v).map(([, , name]) => name)];
  if (named.length > 1) throw new Error(`refused: ${named.join(" and ")} — one data usage preset at a time`);
  const name = named[0] ?? chosen(storage) ?? DEFAULT_PRESET;
  if (!Object.hasOwn(PRESETS, name)) throw new Error(`refused: preset ${JSON.stringify(name)} — ${Object.keys(PRESETS).join(", ")}`);
  return { name, ...PRESETS[name] };
}

/** This device's choice, null while unchosen, unknown, or where the browser keeps no storage. */
export function chosen(storage = globalThis.localStorage) {
  try {
    const name = storage.getItem(STORED);
    return Object.hasOwn(PRESETS, name ?? "") ? name : null;
  } catch {
    return null;
  }
}

export function choosePreset(name, storage = globalThis.localStorage) {
  try {
    storage.setItem(STORED, name);
  } catch {}
}
