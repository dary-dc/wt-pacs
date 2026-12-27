// Stands in for client/decode/wasm-glue.js, which only the controller's ledger imports and this trial never calls.
export const sha256Hex = () => {
  throw new Error("no WebAssembly hasher in this app");
};
