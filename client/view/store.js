/** The frames here, by index, and the downloader for the misses. docs/adr/frame-path.md §3, *Built* */

const same = (a, b) => a.length === b.length && a.every((i, k) => i === b[k]);

export class FrameStore {
  #frames = new Map();
  #arrived;
  #budget;
  #waiting = new Map();
  #order = [];
  #wanted = new Set();
  /** The misses last sent, in their order. */
  asked = [];
  /** Of those, the ones not yet arrived or withheld: a want whose misses equal these is not sent again. */
  #owed = [];
  /** Frames not delivered or refused, by index, with why: never asked again (a lost ask is first asked once more). */
  withheld = new Map();
  /** The index the memory window is centred on; past the budget, the frame farthest from it goes first. */
  near = 0;
  /** Under the worker view, the downloader's client the misses go to; under the page view, none, and the controller asks. */
  downloader = null;

  /** `arrived(i, frame)` hears of each frame new here; `budget` is in frames. */
  constructor({ arrived, budget = Infinity }) {
    this.#arrived = arrived;
    this.#budget = budget;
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
    this.#frames.set(i, frame);
    this.#owed = this.#owed.filter((k) => k !== i);
    while (this.#frames.size > this.#budget) this.#frames.delete(this.#farthest());
    this.#settle(i);
    this.#arrived(i, frame);
    ack();
  }

  /** The controller's want, in its order: its misses replace the last ones sent, unless they are the same. Returns them. */
  want(order) {
    this.#order = order;
    this.#wanted = new Set(order);
    const misses = order.filter((i) => !this.#frames.has(i) && !this.withheld.has(i));
    if (same(misses, this.#owed)) return misses;
    this.asked = this.#owed = misses;
    this.downloader?.want(misses);
    return misses;
  }

  /** The downloader from now on; `sent`, the want that rode its start, followed by any miss found since. */
  link(downloader, sent) {
    this.downloader = downloader;
    if (!same(this.#owed, sent)) downloader.want(this.#owed);
  }

  /** Resolves once frame `i` is here or has failed. */
  arrival(i) {
    if (this.#frames.has(i)) return Promise.resolve();
    if (!this.#waiting.has(i)) this.#waiting.set(i, Promise.withResolvers());
    return this.#waiting.get(i).promise;
  }

  /** Frame `i` no longer owed by the downloader, so the next want sends it again. */
  lost(i) {
    this.#owed = this.#owed.filter((k) => k !== i);
  }

  withhold(i, reason) {
    this.withheld.set(i, reason);
    this.asked = this.asked.filter((k) => k !== i);
    this.#owed = this.#owed.filter((k) => k !== i);
    this.#settle(i);
  }

  #settle(i) {
    this.#waiting.get(i)?.resolve();
    this.#waiting.delete(i);
  }

  /** The frame the want ranks last: one outside it first, then the farthest, and at equal distance the earlier. */
  #farthest() {
    const rank = (i) => 2 * Math.abs(i - this.near) + (i < this.near);
    const last = (keys) => keys.reduce((far, i) => (far === null || rank(i) > rank(far) ? i : far), null);
    const held = [...this.#frames.keys()];
    return last(held.filter((i) => !this.#wanted.has(i))) ?? last(held);
  }
}
