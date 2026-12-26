/** The frames here, by index, and the downloader for the misses. docs/client/evidence/frame-store-owner.md §3, *Built* */

const same = (a, b) => a.length === b.length && a.every((i, k) => i === b[k]);

class FrameStore {
  #frames = new Map();
  #n;
  #arrived;
  #budget;
  #waiting = new Map();
  #order = [];
  #wanted = new Set();
  /** The misses last sent, in their order. */
  asked = [];
  /** Of those, how many lead the rest as the frames to decode: keep-ahead's, the downloader keeps the rest coded. */
  askedDecoded = 0;
  /** Of those, the ones not yet arrived or withheld: a want whose misses equal these is not sent again. */
  #owed = [];
  #owedDecoded = 0;
  /** Frames refused or failed, by index, with why: never asked again (a lost frame is not withheld: it is owed again). */
  withheld = new Map();
  /** The index the memory window is centred on; past the budget, the frame farthest from it goes first. */
  near = 0;
  /** The downloader's client the misses go to, once linked. */
  downloader = null;
  /** Slices shown exact: held here like any frame, never asked of the downloader. */
  exactSlices = new Set();

  /** `arrived(i, frame)` hears of each frame new here; `budget` is in frames; key k is frame k mod `frames`. */
  constructor({ arrived, budget = Infinity, frames = Infinity }) {
    this.#arrived = arrived;
    this.#budget = budget;
    this.#n = frames;
  }

  /** The misses asked and not yet here or withheld. */
  get owed() {
    return this.#owed;
  }

  has(i) {
    return this.#frames.has(i);
  }

  get(i) {
    return this.#frames.get(i);
  }

  keys() {
    return this.#frames.keys();
  }

  put(i, frame, ack = () => {}) {
    if (this.#frames.has(i)) return void ack();
    this.hold(i, frame);
    this.#arrived(i, frame);
    ack();
  }

  /** Frame `i` held as `frame` from now on, in place of any held: a slice's exact frame over its view frame, unannounced. */
  hold(i, frame) {
    this.#frames.set(i, frame);
    this.#forget(i);
    while (this.#frames.size > this.#budget) this.#frames.delete(this.#farthest());
    this.#settle(i);
  }

  /** A level picture its whole frame replaces. */
  drop(i) {
    this.#frames.delete(i);
  }

  /** The controller's want, in its order, its first `decodeFirst` frames the ones held: its misses replace the last ones sent, unless they are the same. Returns them. */
  want(order, decodeFirst = order.length) {
    this.#order = order;
    this.#wanted = new Set(order.slice(0, decodeFirst));
    const misses = order.filter((i) => !this.#frames.has(i) && !this.withheld.has(i) && !this.exactSlices.has(i));
    const decoded = misses.filter((i) => this.#wanted.has(i)).length;
    if (same(misses, this.#owed) && decoded === this.#owedDecoded) return misses;
    this.asked = this.#owed = misses;
    this.askedDecoded = this.#owedDecoded = decoded;
    this.downloader?.want(misses, decoded);
    return misses;
  }

  /** The downloader from now on; `sent`, the want that rode its start, followed by any miss found since. */
  link(downloader, sent) {
    this.downloader = downloader;
    if (!same(this.#owed, sent)) downloader.want(this.#owed, this.#owedDecoded);
  }

  #forget(i) {
    const at = this.#owed.indexOf(i);
    if (at < 0) return;
    this.#owed = this.#owed.filter((k) => k !== i);
    if (at < this.#owedDecoded) this.#owedDecoded -= 1;
  }

  /** Resolves once frame `i` is here or has failed. */
  arrival(i) {
    if (this.#frames.has(i)) return Promise.resolve();
    if (!this.#waiting.has(i)) this.#waiting.set(i, Promise.withResolvers());
    return this.#waiting.get(i).promise;
  }

  /** Frame `i` no longer owed by the downloader, so the next want sends it again. */
  lost(i) {
    this.#forget(i);
  }

  withhold(i, reason) {
    this.withheld.set(i, reason);
    this.asked = this.asked.filter((k) => k !== i);
    this.#forget(i);
    this.#settle(i);
  }

  #settle(i) {
    this.#waiting.get(i)?.resolve();
    this.#waiting.delete(i);
  }

  /** The frame the want ranks last: one outside it first, then the farthest, and at equal distance the earlier. */
  #farthest() {
    const rank = (k) => 2 * Math.abs((k % this.#n) - this.near) + (k % this.#n < this.near);
    const last = (keys) => keys.reduce((far, i) => (far === null || rank(i) > rank(far) ? i : far), null);
    const held = [...this.#frames.keys()];
    return last(held.filter((i) => !this.#wanted.has(i))) ?? last(held);
  }
}
module.exports = { FrameStore };
