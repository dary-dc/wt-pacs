// The lab's edits to the served client/view/controller.js: nothing in the product changes. window-size.md §2, §4
const edit = (s, [a, b]) => {
  if (!s.includes(a)) throw new Error(`controller.js no longer holds: ${a}`);
  return s.replace(a, b);
};

/**
 * The shown event carries the frame's stamps; the window is `w` frames of `frameBytes`; every event carries `decoded`, the
 * frames the decoders delivered, and `delivered`, their pixel bytes, each one `frameBuffer` allocation.
 */
export const served = (source, frameBytes, w) => [
  ["const about = ({ route, refusal, wireBytes, stamps }) => ({ route, refusal, wireBytes,", "const about = ({ route, refusal, wireBytes, stamps, arrived, drawn }) => ({ route, refusal, wireBytes, stamps, arrived, drawn,"],
  ["about: about(f.info) })", "about: about({ ...f.info, arrived: f.arrived, drawn }) })"],
  ["const VIEW_MEMORY = 256 * 2 ** 20;", `const VIEW_MEMORY = ${frameBytes * w};`],
  ["    this.#emit = emit;", "    this.#emit = (type, e) => emit(type, { ...e, decoded: globalThis.__decoded ?? 0, delivered: globalThis.__delivered ?? 0 });"],
  ["  take(f) {\n", "  take(f) {\n    globalThis.__decoded = (globalThis.__decoded ?? 0) + 1;\n    globalThis.__delivered = (globalThis.__delivered ?? 0) + f.info.pixels.byteLength;\n"],
].reduce(edit, source);
