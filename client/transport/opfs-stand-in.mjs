// A stand-in for OPFS in node, for the cache's tests: directories, whole-file writes swapped in at close, a quota.

const notFound = (name) => new DOMException(`${name} not found`, "NotFoundError");

class File {
  bytes = new Uint8Array(0);
  constructor(root) {
    this.root = root;
  }
  async getFile() {
    const bytes = this.bytes;
    return { arrayBuffer: async () => bytes.slice().buffer, text: async () => new TextDecoder().decode(bytes) };
  }
  async createWritable() {
    const parts = [];
    return {
      write: async (d) => void parts.push(typeof d === "string" ? new TextEncoder().encode(d) : new Uint8Array(d)),
      close: async () => {
        const bytes = new Uint8Array(parts.reduce((n, p) => n + p.length, 0));
        parts.reduce((at, p) => (bytes.set(p, at), at + p.length), 0);
        if (this.root.used() - this.bytes.length + bytes.length > this.root.quota) throw new DOMException("over quota", "QuotaExceededError");
        this.bytes = bytes;
      },
    };
  }
}

class Directory {
  entries = new Map();
  constructor(root) {
    this.root = root ?? this;
  }
  async getDirectoryHandle(name, { create = false } = {}) {
    if (!this.entries.has(name) && create) this.entries.set(name, new Directory(this.root));
    if (!(this.entries.get(name) instanceof Directory)) throw notFound(name);
    return this.entries.get(name);
  }
  async getFileHandle(name, { create = false } = {}) {
    if (!this.entries.has(name) && create) this.entries.set(name, new File(this.root));
    if (!(this.entries.get(name) instanceof File)) throw notFound(name);
    return this.entries.get(name);
  }
  async removeEntry(name, { recursive = false } = {}) {
    if (this.entries.get(name)?.entries?.size && !recursive) throw new DOMException(`${name} is not empty`, "InvalidModificationError");
    if (!this.entries.delete(name)) throw notFound(name);
  }
  async *keys() {
    yield* [...this.entries.keys()];
  }
  /** Bytes held under this directory. */
  used() {
    return [...this.entries.values()].reduce((n, e) => n + (e instanceof File ? e.bytes.length : e.used()), 0);
  }
}

/** A fresh origin's root, holding at most `quota` bytes. */
export function standInRoot(quota = Infinity) {
  const root = new Directory();
  root.quota = quota;
  return root;
}

/** The file of frame `i` under `key`, for a test to damage. */
export const frameFile = async (root, key, i) => (await (await root.getDirectoryHandle("coded")).getDirectoryHandle(encodeURIComponent(key))).getFileHandle(String(i));
