// The dev image's web stage on loopback, as the image runs it: nginx at the Containerfile's digest with the product's templates
// and entrypoint, the page over TLS and HTTP/3 on 443, the pair from series-server on 4433 (the view) and 4434 (its exact series).
// url.mjs's and bench.mjs's. docs/design/us-element-play.md §8
import { execFileSync, spawn } from "node:child_process";
import { chmodSync, cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = new URL("../../..", import.meta.url).pathname;
export const NAME = "wtpacs-element-url";
const IMAGE = `${process.env.REGISTRY ?? "docker.io/library"}/${readFileSync(path.join(ROOT, "deploy/Containerfile"), "utf8").match(/^FROM \$\{REGISTRY\}\/(nginx:\S+) AS web$/m)[1]}`;
const run = (cmd, args, opts = {}) => execFileSync(cmd, args, { cwd: ROOT, stdio: ["ignore", "pipe", "inherit"], ...opts });

/** The base64 SHA-256 of the dev certificate's key, for Chromium's `--ignore-certificate-errors-spki-list`. */
export function spki() {
  run("bash", ["server/scripts/gen_dev_cert.sh", "--if-needed"]);
  return execFileSync("bash", ["-c", "openssl x509 -in server/dev-cert/cert.pem -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64"], { cwd: ROOT, encoding: "utf8" }).trim();
}

/** The page's files once, the dev set with both views, the transport files naming the pair. */
function webRoot(work) {
  const web = path.join(work, "web");
  if (existsSync(web)) return web;
  run("bash", ["deploy/web-files.sh", web], { env: { ...process.env, WEB_SET: "dev", VIEWS: "view view-element" } });
  cpSync(path.join(ROOT, "client/transport/ts/dist"), path.join(web, "client/transport/ts/dist"), { recursive: true });
  const cert = JSON.parse(readFileSync(path.join(ROOT, "client/dev-transport.json"))).cert_sha256;
  for (const [dir, port] of [["wt", 4433], ["exact-wt", 4434]]) {
    mkdirSync(path.join(web, dir));
    writeFileSync(path.join(web, dir, "dev-transport.json"), JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: cert }));
  }
  return web;
}

/**
 * Serves `studies/<lossy>` (its `.sbnd`, metadata and `.mp4`) and its exact series; resolves once the page answers.
 * `entrypoint` rewrites the image's entrypoint (a mutant). Returns the pair's and nginx's host pids, the log and `stop`.
 */
export async function serveWeb(studies, lossy, exact, { entrypoint = (s) => s } = {}) {
  spki();
  const work = mkdtempSync(path.join(tmpdir(), "element-web-"));
  chmodSync(work, 0o755);
  const tls = ["--cert-pem", "server/dev-cert/cert.pem", "--key-pem", "server/dev-cert/key.pem"];
  const pair = [[4433, lossy], [4434, exact]].map(([port, id]) =>
    spawn(path.join(ROOT, "target/release/series-server"), ["--port", String(port), "--series", path.join(studies, `${id}.sbnd`), ...tls], { cwd: ROOT, stdio: ["ignore", "pipe", "pipe"] }));
  const gone = pair.map((p) => new Promise((r) => p.once("exit", r)));
  // Each serves once it names its URL; one that exits first could not bind its port.
  await Promise.all(pair.map((p) => new Promise((resolve, reject) => {
    let said = "";
    p.stdout.on("data", (d) => ((said += d), /wt_url=/.test(said) && resolve()));
    let err = "";
    p.stderr.on("data", (d) => (err = (err + d).slice(-300)));
    p.once("exit", (c) => reject(new Error(`series-server exited ${c} before serving: ${err}`)));
  }))).catch(async (e) => {
    pair.forEach((p) => p.kill());
    await Promise.all(gone);
    throw e;
  });
  const web = webRoot(work);
  const tlsDir = path.join(work, "tls");
  mkdirSync(tlsDir);
  for (const f of ["cert.pem", "key.pem"]) cpSync(path.join(ROOT, "server/dev-cert", f), path.join(tlsDir, f));
  const entry = path.join(work, "entrypoint.sh");
  writeFileSync(entry, entrypoint(readFileSync(path.join(ROOT, "deploy/nginx/entrypoint.sh"), "utf8")), { mode: 0o755 });
  run("chmod", ["-R", "a+rX", work]);
  const templates = ["wt-pacs.conf.template", "visit-report.conf", "websocket.conf", "element.conf"].flatMap((f) => ["-v", `${path.join(ROOT, "deploy/nginx", f)}:/etc/nginx/templates/${f}:ro`]);
  execFileSync("docker", ["rm", "-f", NAME], { stdio: "ignore" });
  run("docker", ["run", "-d", "--rm", "--name", NAME, "--network", "host", "-e", `SERIES=${lossy}`, "-e", `EXACT_SERIES=${exact}`, "-e", "WS_UPSTREAM=",
    "-v", `${studies}:/studies:ro`, "-v", `${web}:/srv/wt-pacs:ro`, "-v", `${tlsDir}:/tls:ro`, "-v", `${entry}:/usr/local/bin/entrypoint.sh:ro`, ...templates,
    "--entrypoint", "/usr/local/bin/entrypoint.sh", IMAGE]);
  for (let k = 0; k < 40; k++) {
    try {
      execFileSync("curl", ["-sk", "-o", "/dev/null", "-f", "https://127.0.0.1/"]);
      break;
    } catch {
      await new Promise((r) => setTimeout(r, 250));
    }
  }
  const nginx = run("docker", ["top", NAME, "-o", "pid"], { encoding: "utf8" }).split("\n").slice(1).map(Number).filter(Boolean);
  return {
    pids: { "series-server": pair.map((p) => p.pid), nginx },
    log: () => run("docker", ["logs", NAME], { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }),
    config: () => run("docker", ["exec", NAME, "nginx", "-T"], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }),
    /** Resolves once the pair has exited, its ports free. */
    stop() {
      pair.forEach((p) => p.kill());
      execFileSync("docker", ["rm", "-f", NAME], { stdio: "ignore" });
      rmSync(work, { recursive: true, force: true });
      return Promise.all(gone);
    },
  };
}
