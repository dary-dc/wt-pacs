// One process's memory, in kB, from `adb shell dumpsys meminfo`'s summary and from its `/proc/<pid>/status`. window-size.md §4
/** Its line in "Total PSS by process:" and, where Android prints it, "Total RSS by process:"; null where absent. */
export function byPid(text, pid) {
  const read = (kind) => {
    const section = new RegExp(`^Total ${kind} by process:\\n((?:[ \\t]+\\S.*(?:\\n|$))*)`, "m").exec(text)?.[1] ?? "";
    const line = section.split("\n").find((l) => new RegExp(`\\(pid ${pid}[ )]`).test(l));
    return line ? Number(/([\d,]+)K:/.exec(line)[1].replaceAll(",", "")) : null;
  };
  return { pssKb: read("PSS"), rssKb: read("RSS") };
}

/** VmRSS and VmSwap of `adb shell cat /proc/<pid>/status`, in kB; null where absent (a process gone, or no swap line). */
export function statusKb(text) {
  const read = (field) => {
    const m = new RegExp(`^${field}:\\s+(\\d+) kB$`, "m").exec(text);
    return m ? Number(m[1]) : null;
  };
  return { vmRssKb: read("VmRSS"), vmSwapKb: read("VmSwap") };
}
