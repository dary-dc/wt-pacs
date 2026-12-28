// The product's decoder with every decode handed on `ms` late: the page's decode held, a lab lever.
// docs/app/evidence/redial-while-the-page-holds-the-memory.md §Protocol
import "/client/decode/decoder.js";

const ms = Number(new URL(import.meta.url).searchParams.get("ms"));
const decoder = globalThis.onmessage;
globalThis.onmessage = (e) => (e.data?.kind === "decode" ? setTimeout(() => decoder(e), ms) : decoder(e));
