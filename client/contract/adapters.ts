/**
 * One surface, three implementations behind it: TypeScript and WASM over WebTransport, TypeScript
 * over a WebSocket. Each is handed to the clauses as it is; what differs is only how it is loaded.
 * Another implementation writes one of these and inherits every test.
 */
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import type { ConformantSession, ConnectOptions } from "./clauses.ts";
import { type AppGift, type AppLinkKind, appOptions, doneWithEach, installAppScheme, type JournalReader, type PlacedSession } from "./fake-app.ts";

export type { ConformantFrame, ConformantSession } from "./clauses.ts";

export type Implementation = {
  name: string;
  /** Dials a WebSocket, not WebTransport: one ordered stream, driven by fake-websocket.ts. */
  overWebSocket?: true;
  connect(url: string, certHash: string, options?: ConnectOptions): Promise<ConformantSession>;
};

/** Resolved from the tree, not from import.meta.url, which moves when this file is bundled. */
function repoRoot(): string {
  let at = path.dirname(new URL(import.meta.url).pathname);
  for (let i = 0; i < 8; i++) {
    if (fs.existsSync(path.join(at, "Cargo.lock"))) return at;
    at = path.dirname(at);
  }
  return process.cwd();
}

const root = repoRoot();

async function load(rel: string) {
  return import(pathToFileURL(path.join(root, rel)).href);
}

export async function typescriptImpl(): Promise<Implementation> {
  return sessionImpl("transport-ts", "client/transport/ts/dist/session.js");
}

export async function websocketImpl(): Promise<Implementation> {
  return { ...(await sessionImpl("transport-ws", "client/transport/ts/dist/ws-session.js")), overWebSocket: true };
}

/** The app shells' links, their native side fake-app.ts's: docs/native/evidence/viewer-without-socket.md. */
export async function appImpl(kind: AppLinkKind): Promise<Implementation> {
  const { TransportSession } = await load("client/transport/ts/dist/app-session.js");
  if (kind === "scheme") installAppScheme();
  return {
    name: `transport-app-${kind}`,
    overWebSocket: true,
    connect: async (url, certHash, options) => {
      const o = appOptions(kind, options);
      const s = await TransportSession.connect(url, certHash, o);
      return o.app ? doneWithEach(s, o.app.port) : s;
    },
  };
}

/** The app client's journal reader, for the journal's own clauses. */
export async function appJournal(): Promise<JournalReader> {
  return (await load("client/transport/ts/dist/app-session.js")).Journal;
}

/** The `app` client with no wrapper, its frames left in shared memory for the shared memory's own clauses. */
export async function appDial(): Promise<(app: AppGift) => Promise<PlacedSession>> {
  const { TransportSession } = await load("client/transport/ts/dist/app-session.js");
  return (app) => TransportSession.connect("https://contract.invalid/", "", { wsUrl: "port:", app });
}

async function sessionImpl(name: string, bundle: string): Promise<Implementation> {
  const { TransportSession } = await load(bundle);
  return { name, connect: (url, certHash, options) => TransportSession.connect(url, certHash, options) };
}

/** The product's build, or another of the same client: `WTPACS_WASM_PKG` runs the suite on a
 *  feature build without displacing `pkg/`. */
export const WASM_PKG = process.env.WTPACS_WASM_PKG || path.join(root, "client/transport/wasm/pkg");

export function wasmBuilt(): boolean {
  return fs.existsSync(path.join(WASM_PKG, "transport_wasm_bg.wasm"));
}

export async function wasmImpl(): Promise<Implementation> {
  const mod = await import(pathToFileURL(path.join(WASM_PKG, "transport_wasm.js")).href);
  await mod.default({
    module_or_path: fs.readFileSync(path.join(WASM_PKG, "transport_wasm_bg.wasm")),
  });
  return {
    name: "transport-wasm",
    connect: (url, certHash, options) => mod.TransportSessionHandle.connect(url, certHash, options),
  };
}
