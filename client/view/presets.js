/** The data usage presets, in order of data used: the only place that names one. docs/client/evidence/ask-model.md §14 */

/** `decode`: frames of the order around the reader decoded and held, at most the memory window. `says`: the setting's line. */
export const PRESETS = {
  "on-demand": { decode: 1, says: "On demand: only the frame you look at; each step waits on the link" },
  nearby: { decode: Infinity, says: "Nearby: the frames around you that fit in memory, ready to show" },
};
export const DEFAULT_PRESET = "nearby";
const STORED = "wt-pacs.data-usage";
/** Links' former names, of on demand and of a setting since removed: refused, never read as the default. client/README.md §The viewer */
const RETIRED = ["fill", "window"];
/** Presets since removed, read as nearby so that a saved choice or a shared link still opens. client/README.md §The viewer */
const REMOVED = ["wider", "whole-series"];

/** The preset `?preset=` names, else the one chosen on this device, else the default; throws on a retired or unknown name. */
export function presetOf(q, storage = globalThis.localStorage) {
  const retired = RETIRED.find((k) => q.has(k));
  if (retired) throw new Error(`refused: ?${retired} — ?preset= names the data usage: ${Object.keys(PRESETS).join(", ")}`);
  const linked = q.get("preset");
  const name = REMOVED.includes(linked) ? "nearby" : (linked ?? chosen(storage) ?? DEFAULT_PRESET);
  if (!Object.hasOwn(PRESETS, name)) throw new Error(`refused: preset ${JSON.stringify(name)} — ${Object.keys(PRESETS).join(", ")}`);
  return { name, ...PRESETS[name] };
}

/** This device's choice, null while unchosen, unknown, or where the browser keeps no storage. */
export function chosen(storage = globalThis.localStorage) {
  try {
    const name = storage.getItem(STORED);
    return REMOVED.includes(name) ? "nearby" : Object.hasOwn(PRESETS, name ?? "") ? name : null;
  } catch {
    return null;
  }
}

export function choosePreset(name, storage = globalThis.localStorage) {
  try {
    storage.setItem(STORED, name);
  } catch {}
}
