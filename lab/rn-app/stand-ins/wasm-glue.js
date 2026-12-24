// controller.js's `ledger` imports this for a hash it never takes here: the page's WASM is not in the app.
export const sha256Hex = () => {
  throw new Error("no WASM in the app");
};
