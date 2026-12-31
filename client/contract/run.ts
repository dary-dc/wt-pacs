/**
 * Node entry: the clauses in clauses.ts against every client implementation, over the fake
 * WebTransport or WebSocket installed on the global scope.
 *
 *   bash client/transport/ts/build.sh && node client/contract/run.mjs [transport-ts|transport-ws]
 *
 * With no name, each implementation runs in its own process, side by side: the fakes are global to a process.
 * The WASM client speaks no `want` yet, so it is not among them. docs/CLIENTS.md §The seam
 */
import { spawn } from "node:child_process";
import { FakeTransport, installFakeTransport } from "./fake-transport.ts";
import { FakeWebSocket, installFakeWebSocket } from "./fake-websocket.ts";
import { type Implementation, typescriptImpl, websocketImpl } from "./adapters.ts";
import { runClauses, runSessionClauses, type SessionRig } from "./clauses.ts";
import { type RingFake, runRing } from "./ring.ts";

const CERT = "ab".repeat(32);
let failed = 0;
let ran = 0;
const inapplicable: string[] = [];

function check(cond: boolean, what: string) {
  ran += 1;
  if (!cond) {
    console.error(`  FAIL: ${what}`);
    failed += 1;
  }
}

type Fake = Omit<RingFake, "last"> & {
  dials(): number;
  hangNext(): void;
  refuseNext(closeCode: number, reason: string): void;
  last(): FakeTransport | FakeWebSocket;
};

const overWebTransport: Fake = {
  install: installFakeTransport,
  dials: () => FakeTransport.dials,
  hangNext: () => void (FakeTransport.hangNext = 1),
  refuseNext: (closeCode, reason) => void (FakeTransport.refuseNext = { closeCode, reason }),
  last: () => FakeTransport.last,
};

const overWebSocket: Fake = {
  install: installFakeWebSocket,
  dials: () => FakeWebSocket.dials,
  hangNext: () => void (FakeWebSocket.hangNext = 1),
  refuseNext: (closeCode, reason) => void (FakeWebSocket.refuseNext = { closeCode, reason }),
  last: () => FakeWebSocket.last,
};

function nodeRig(impl: Implementation, fake: Fake): SessionRig {
  let dialsAtOpen = 0;
  const dial: SessionRig["dial"] = (certHash, options) => {
    fake.install();
    dialsAtOpen = fake.dials();
    return impl.connect("https://contract.invalid/", certHash, options);
  };
  return {
    name: impl.name,
    closure: "fail",
    open: () => dial(CERT, {}),
    dial,
    hangNextDial: fake.hangNext,
    refuseNextDial: fake.refuseNext,
    dialUrl: () => fake.last().url,
    dialOptions: () => (fake.last() as FakeTransport).options as { serverCertificateHashes?: unknown[] },
    pushUnreadableFrame: (i) => (fake.last() as FakeTransport).pushUnreadableFrame(i),
    fake: () => ({
      pushFrame: async (i, c) => fake.last().pushFrame(i, c),
      pushOnOneStream: async (frames) => fake.last().pushOnOneStream(frames),
      pushTruncatedFrame: async (i, c, sent) => fake.last().pushTruncatedFrame(i, c, sent),
      trickleFrame: async (i, c, n, ms) => fake.last().trickleFrame(i, c, n, ms),
      serverClose: async (code, reason, endStreams) => fake.last().serverClose(code, reason, endStreams),
      controlMessages: async () => fake.last().controlMessages(),
      didClose: async () => fake.last().didClose,
    }),
    dialsSinceOpen: async () => fake.dials() - dialsAtOpen,
    oneStream: impl.overWebSocket
      ? (what) => void inapplicable.push(`${what} — one ordered stream carries every frame`)
      : undefined,
    cannotPin: impl.overWebSocket
      ? (what) => void inapplicable.push(`${what} — a WebSocket cannot pin; the browser's trust store decides`)
      : undefined,
  };
}

const CLIENTS = ["transport-ts", "transport-ws"];
const only = process.argv[2];
if (!only) {
  const runs = await Promise.all(CLIENTS.map((name) => new Promise<{ out: string; code: number }>((resolve) => {
    const child = spawn(process.execPath, [process.argv[1], name]);
    let out = "";
    child.stdout.on("data", (d) => (out += d));
    child.stderr.on("data", (d) => (out += d));
    child.on("exit", (code) => resolve({ out, code: code ?? 1 }));
  })));
  const total = { ran: 0, failed: 0, inapplicable: [] as string[] };
  for (const { out, code } of runs) {
    const tally = out.match(/^RESULT (.*)$/m);
    process.stdout.write(out.replace(/^RESULT .*\n?/m, ""));
    if (!tally) {
      console.error(`  FAIL: an implementation's process ended (code ${code}) without a result`);
      total.failed += 1;
      continue;
    }
    const r = JSON.parse(tally[1]);
    total.ran += r.ran;
    total.failed += r.failed;
    total.inapplicable.push(...r.inapplicable);
  }
  report(total.ran, total.failed, total.inapplicable, CLIENTS.length);
  process.exit(total.failed ? 1 : 0);
}
if (!CLIENTS.includes(only)) {
  console.error(`unknown implementation ${only}: one of ${CLIENTS.join(", ")}`);
  process.exit(2);
}

function report(ran: number, failed: number, inapplicable: string[], impls: number) {
  if (inapplicable.length) {
    console.log(`\n  not applicable, and not counted as passing:`);
    for (const what of inapplicable) console.log(`    ${what}`);
  }
  console.log(
    `\ncontract: ${ran - failed}/${ran} checks passed across ${impls} implementations; ` +
      `${inapplicable.length} not applicable`,
  );
}

console.log(`\n${only}`);
const impl = await { "transport-ts": typescriptImpl, "transport-ws": websocketImpl }[only]!();
const fake = impl.overWebSocket ? overWebSocket : overWebTransport;
const rig = nodeRig(impl, fake);
await runClauses(rig, check);
await runSessionClauses(rig, check);
await runRing(impl, fake, check);
console.log(`RESULT ${JSON.stringify({ ran, failed, inapplicable })}`);
process.exit(failed ? 1 : 0);
