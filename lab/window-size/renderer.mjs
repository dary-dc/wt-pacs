// The visit's renderer, from each renderer's CPU time in `/proc/<pid>/stat` read through `adb shell`. window-size.md §4
/** USER_HZ, the tick of /proc's utime and stime: 100 on every Android ABI. */
const TICKS_PER_S = 100;
/** A winner below this multiple of the runner-up's growth is no winner: the row is an error. */
const MARGIN = 2;

/** pid → CPU seconds (user + system) from the concatenated stat lines `cat` printed; a pid it could not read is absent. */
export function cpuByPid(text) {
  const cpu = new Map();
  for (const line of text.split("\n")) {
    const close = line.lastIndexOf(")");
    if (close < 0) continue;
    const rest = line.slice(close + 2).split(" ");
    cpu.set(Number(line.split(" ", 1)[0]), (Number(rest[11]) + Number(rest[12])) / TICKS_PER_S);
  }
  return cpu;
}

/** The renderer whose CPU grew most since `before`, the fill's decodes being its work; throws unless it clearly did. */
export function visitRenderer(before, after) {
  const [first, second] = [...after]
    .map(([pid, s]) => ({ pid, cpuS: Math.round((s - (before.get(pid) ?? 0)) * 10) / 10 }))
    .sort((a, b) => b.cpuS - a.cpuS);
  const runnerUpCpuS = second?.cpuS ?? null;
  if (!first || first.cpuS <= 0) throw new Error(`no renderer's CPU grew over the visit (${after.size} read)`);
  if (runnerUpCpuS !== null && first.cpuS < MARGIN * runnerUpCpuS) {
    throw new Error(`renderer ${first.pid} grew ${first.cpuS} s, not ${MARGIN}× the runner-up's ${runnerUpCpuS} s`);
  }
  return { pid: first.pid, cpuS: first.cpuS, runnerUpCpuS };
}
