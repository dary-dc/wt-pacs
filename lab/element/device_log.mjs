// The phone's device log for a cell, streamed to a file so a long cell outlives no ring buffer; load_decoders.py reads it.
import { spawn, execFileSync } from "node:child_process";
import { createWriteStream } from "node:fs";

export function deviceLog(file) {
  execFileSync("adb", ["logcat", "-c"]);
  const sink = createWriteStream(file);
  const adb = spawn("adb", ["logcat", "-v", "epoch"], { stdio: ["ignore", "pipe", "inherit"] });
  adb.stdout.pipe(sink);
  return () => new Promise((done) => {
    sink.on("close", done);
    adb.kill();
  });
}

/** The page's own clock, which on the phone is the device log's. */
export const wallNow = (page) => page.evaluate(() => Date.now());
