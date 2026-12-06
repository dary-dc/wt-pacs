/**
 * The downloader's rig: adapts DownloaderClient to the conformant surface and drives the
 * fake transport inside its worker over the BroadcastChannel fake-session.ts listens on.
 * The page passes DownloaderClient in, so its worker URLs resolve from its own module, and
 * the client the downloader dials through, `ts` or `wasm`.
 */
import { type ConformantFrame, type ConformantSession, type Rig, runClauses } from "./clauses.ts";
import { CERT, started, tally } from "./rig-util.ts";
import { workerFake } from "./worker-fake.ts";

type Downloader = {
  requestFrame(index: number): Promise<{ frameIndex: number; bytes: Uint8Array; timing: { askMs: number; lastChunkMs: number } }>;
  fill(indices: number[]): void;
  cancel(): void;
  stats(): { inFlight: number };
  close(): void;
};

type DownloaderCtor = {
  connect(url: string, certHash: string, opts: Record<string, unknown>): Promise<Downloader>;
};

const range = (from: number, to: number) => Array.from({ length: to - from + 1 }, (_, k) => from + k);

type Route = {
  onFrame: (f: ConformantFrame) => void;
  onError: (frameIndex: number, reason: string) => void;
};

/** The downloader pushes fill frames to the callback it was opened with; `route` points it at the clause's. */
function adapt(c: Downloader, route: Route): ConformantSession {
  return {
    requestFrame: (i) => c.requestFrame(i),
    fillFrames(from, to, onFrame, onError) {
      route.onFrame = onFrame;
      route.onError = onError ?? (() => {});
      c.fill(range(from, to));
      return performance.now();
    },
    endStream: async () => c.cancel(),
    stats: () => c.stats(),
    close: () => c.close(),
  };
}

function downloaderRig(DownloaderClient: DownloaderCtor, name: string, client: string): Rig {
  let world = 0;
  let handle: ReturnType<typeof workerFake> | null = null;
  return {
    name,
    closure: "redial",
    async open() {
      const ch = `wtpacs-contract-${++world}`;
      handle = workerFake(ch);
      const route: Route = { onFrame: () => {}, onError: () => {} };
      const connect = DownloaderClient.connect("https://contract.invalid/", CERT, {
        port: new Worker("/client/transport/downloader.js", { type: "module" }),
        decode: false,
        decoders: 0,
        // These clauses are the transport surface's; resumption is the downloader's own, and
        // dispatch-rig.ts owns it — with it on, a dead session is resumed instead of reported.
        survival: false,
        transport: `/client/contract/dist/fake-session.js?ch=${ch}&client=${client}`,
        onFrame: (f: ConformantFrame) => route.onFrame(f),
        onError: (f: { frameIndex: number; reason: string }) => route.onError(f.frameIndex, f.reason),
      });
      return adapt(await started(connect), route);
    },
    fake: () => {
      if (!handle) throw new Error("fake() before open()");
      return handle;
    },
    dialsSinceOpen: () => {
      if (!handle) throw new Error("dialsSinceOpen() before open()");
      return handle.dials();
    },
  };
}

/** Entry for the page: run every clause against the downloader, report, and say done. */
export async function run(DownloaderClient: DownloaderCtor, log: (line: string) => void, _only?: string[], client = "ts"): Promise<void> {
  const name = client === "ts" ? "downloader" : `downloader-${client}`;
  const strays: string[] = [];
  addEventListener("unhandledrejection", (e) => {
    e.preventDefault();
    strays.push(String(e.reason?.message ?? e.reason));
  });
  await tally(log, name, `contract over ${client}`, async (check) => {
    await runClauses(downloaderRig(DownloaderClient, name, client), check);
    if (strays.length) log(`\n  ${strays.length} abandoned waiter(s) rejected after their fill was cancelled`);
  });
}
