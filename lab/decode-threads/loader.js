/**
 * A decoder descriptor's glue for a threaded lab build, which the product's decoders no longer start:
 * lab/decode-threads/README.md. Loads in the page or in Node (threadedGlue) and in the decoder's worker (threaded).
 */
const SELF = "/lab/decode-threads/loader.js";

/** A one-line glue, as a data: URL, whose factory `name` starts `glue` from its own URL and opens dav1d with `threads`. */
export function threadedGlue({ glue, name, threads }) {
  const line = `var ${name} = async (o) => (await import(${JSON.stringify(SELF)})).threaded(o, ${JSON.stringify({ glue, name, threads })});`;
  return `data:text/javascript,${encodeURIComponent(line)}`;
}

export async function threaded(o, { glue, name, threads }) {
  const src = await (await fetch(glue)).text();
  const factory = new Function(`${src}\nreturn typeof Module !== "undefined" ? Module : ${name};`).call(globalThis);
  const M = await factory({ ...o, mainScriptUrlOrBlob: glue });
  if (threads !== undefined) {
    const open = M._av1_open;
    M._av1_open = () => open(threads);
  }
  return M;
}
