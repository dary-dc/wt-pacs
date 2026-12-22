/** The paint settle by a one-pixel read, which in Firefox also waits on the page: client/paint/README.md §When a paint has executed */
export function settle(gl) {
  gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
}
